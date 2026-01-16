from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Shift, Booking, SupplyRequest, SupplyItem
from database import init_db
from datetime import datetime, date, time, timedelta
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bakery.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
init_db(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Template context processor - makes date, timedelta, datetime, time available in all templates
@app.context_processor
def utility_processor():
    return dict(date=date, timedelta=timedelta, datetime=datetime, time=time)

# ---------- Error Handlers ----------
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403

# ---------- Public Routes ----------
@app.route('/')
def index():
    # Show upcoming shifts (next 7 days)
    upcoming_date = date.today() + timedelta(days=7)
    shifts = Shift.query.filter(
        Shift.date >= date.today(),
        Shift.date <= upcoming_date,
        Shift.status == 'open'
    ).order_by(Shift.date, Shift.start_time).all()
    
    # Filter shifts that are bookable (24+ hours away)
    bookable_shifts = [shift for shift in shifts if shift.is_bookable()]
    
    return render_template('index.html', shifts=bookable_shifts)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        name = request.form.get('name')
        phone = request.form.get('phone')
        password = request.form.get('password')
        
        # Check if user exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('register'))
        
        # Create new worker user
        user = User(
            email=email,
            name=name,
            phone=phone,
            role='worker',
            skills=request.form.get('skills', ''),
            availability=request.form.get('availability', '')
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            
            # Redirect based on role
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'bakery':
                return redirect(url_for('bakery_dashboard'))
            elif user.role == 'supply':
                return redirect(url_for('supply_dashboard'))
            else:
                return redirect(url_for('worker_dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# ---------- Worker Routes ----------
@app.route('/worker/dashboard')
@login_required
def worker_dashboard():
    if current_user.role != 'worker':
        return redirect(url_for('index'))
    
    # Get upcoming booked shifts
    bookings = Booking.query.filter_by(
        worker_id=current_user.id,
        status='confirmed'
    ).join(Shift).filter(Shift.date >= date.today()).order_by(Shift.date).all()
    
    # Get available shifts
    upcoming_date = date.today() + timedelta(days=14)
    available_shifts = Shift.query.filter(
        Shift.date >= date.today(),
        Shift.date <= upcoming_date,
        Shift.status == 'open',
        Shift.workers_booked < Shift.workers_needed
    ).order_by(Shift.date, Shift.start_time).all()
    
    # Filter shifts that are bookable
    available_shifts = [shift for shift in available_shifts if shift.is_bookable()]
    
    return render_template('dashboard.html', 
                         bookings=bookings,
                         available_shifts=available_shifts,
                         user_role='worker')

@app.route('/worker/profile', methods=['GET', 'POST'])
@login_required
def worker_profile():
    if current_user.role != 'worker':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name)
        current_user.phone = request.form.get('phone', current_user.phone)
        current_user.skills = request.form.get('skills', current_user.skills)
        current_user.availability = request.form.get('availability', current_user.availability)
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('worker_profile'))
    
    return render_template('worker_profile.html')

@app.route('/worker/book_shift/<int:shift_id>', methods=['POST'])
@login_required
def book_shift(shift_id):
    if current_user.role != 'worker':
        return jsonify({'error': 'Unauthorized'}), 403
    
    shift = Shift.query.get_or_404(shift_id)
    
    # Check if shift is bookable
    if not shift.is_bookable():
        flash('Cannot book shift less than 24 hours before start time', 'error')
        return redirect(url_for('worker_dashboard'))
    
    # Check if already booked
    existing_booking = Booking.query.filter_by(
        shift_id=shift_id,
        worker_id=current_user.id
    ).first()
    
    if existing_booking:
        flash('You have already booked this shift', 'error')
        return redirect(url_for('worker_dashboard'))
    
    # Check if shift has available spots
    if shift.spots_available() <= 0:
        flash('No available spots for this shift', 'error')
        return redirect(url_for('worker_dashboard'))
    
    # Create booking
    booking = Booking(
        shift_id=shift_id,
        worker_id=current_user.id,
        status='confirmed'
    )
    
    # Update shift booked count
    shift.workers_booked += 1
    
    # Check if shift is now filled
    if shift.workers_booked >= shift.workers_needed:
        shift.status = 'filled'
    
    db.session.add(booking)
    db.session.commit()
    
    flash('Shift booked successfully!', 'success')
    return redirect(url_for('worker_dashboard'))

@app.route('/worker/cancel_booking/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    if current_user.role != 'worker':
        return jsonify({'error': 'Unauthorized'}), 403
    
    booking = Booking.query.get_or_404(booking_id)
    
    # Check if user owns this booking
    if booking.worker_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('worker_dashboard'))
    
    # Check if cancellation is allowed (at least 12 hours before shift)
    shift = booking.shift
    shift_datetime = datetime.combine(shift.date, shift.start_time)
    
    if shift_datetime <= datetime.now() + timedelta(hours=12):
        flash('Cannot cancel shift less than 12 hours before start', 'error')
        return redirect(url_for('worker_dashboard'))
    
    # Update booking
    booking.status = 'cancelled'
    booking.cancelled_at = datetime.utcnow()
    
    # Update shift
    shift.workers_booked -= 1
    if shift.status == 'filled':
        shift.status = 'open'
    
    db.session.commit()
    
    flash('Booking cancelled successfully', 'success')
    return redirect(url_for('worker_dashboard'))

# ---------- Bakery Personnel Routes ----------
@app.route('/bakery/dashboard')
@login_required
def bakery_dashboard():
    if current_user.role not in ['bakery', 'admin']:
        return redirect(url_for('index'))
    
    # Get upcoming shifts posted by this user
    upcoming_shifts = Shift.query.filter(
        Shift.posted_by_id == current_user.id,
        Shift.date >= date.today()
    ).order_by(Shift.date, Shift.start_time).all()
    
    # Get supply requests by this user
    supply_requests = SupplyRequest.query.filter_by(
        requested_by_id=current_user.id
    ).order_by(SupplyRequest.created_at.desc()).limit(10).all()
    
    return render_template('dashboard.html', 
                         upcoming_shifts=upcoming_shifts,
                         supply_requests=supply_requests,
                         user_role='bakery')

@app.route('/bakery/shifts')
@login_required
def bakery_shifts():
    if current_user.role not in ['bakery', 'admin']:
        return redirect(url_for('index'))
    
    shifts = Shift.query.filter_by(posted_by_id=current_user.id)\
        .order_by(Shift.date.desc()).all()
    
    return render_template('shifts.html', 
                         shifts=shifts,
                         now=datetime.utcnow())

@app.route('/bakery/post_shift', methods=['GET', 'POST'])
@login_required
def post_shift():
    if current_user.role not in ['bakery', 'admin']:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            date_str = request.form.get('date')
            start_time_str = request.form.get('start_time')
            end_time_str = request.form.get('end_time')
            
            shift_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            start_time = datetime.strptime(start_time_str, '%H:%M').time()
            end_time = datetime.strptime(end_time_str, '%H:%M').time()
            
            shift = Shift(
                date=shift_date,
                start_time=start_time,
                end_time=end_time,
                workers_needed=int(request.form.get('workers_needed')),
                wage=float(request.form.get('wage')),
                posted_by_id=current_user.id
            )
            
            db.session.add(shift)
            db.session.commit()
            
            flash('Shift posted successfully!', 'success')
            return redirect(url_for('bakery_dashboard'))
        except Exception as e:
            flash(f'Error creating shift: {str(e)}', 'error')
    
    return render_template('post_shift.html')

@app.route('/bakery/cancel_shift/<int:shift_id>', methods=['POST'])
@login_required
def cancel_shift(shift_id):
    if current_user.role not in ['bakery', 'admin']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    shift = Shift.query.get_or_404(shift_id)
    
    # Check if user posted this shift
    if shift.posted_by_id != current_user.id and current_user.role != 'admin':
        flash('Unauthorized', 'error')
        return redirect(url_for('bakery_dashboard'))
    
    shift.status = 'cancelled'
    db.session.commit()
    
    flash('Shift cancelled successfully', 'success')
    return redirect(url_for('bakery_dashboard'))

@app.route('/bakery/supply_requests')
@login_required
def bakery_supply_requests():
    if current_user.role not in ['bakery', 'admin']:
        return redirect(url_for('index'))
    
    requests = SupplyRequest.query.filter_by(
        requested_by_id=current_user.id
    ).order_by(SupplyRequest.created_at.desc()).all()
    
    return render_template('supply_requests.html', 
                         requests=requests,
                         now=datetime.utcnow())

@app.route('/bakery/new_supply_request', methods=['GET', 'POST'])
@login_required
def new_supply_request():
    if current_user.role not in ['bakery', 'admin']:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            # Generate request number
            request_number = f"REQ{random.randint(1000, 9999)}"
            
            # Create supply request
            supply_request = SupplyRequest(
                request_number=request_number,
                requested_by_id=current_user.id,
                date_needed=datetime.strptime(request.form.get('date_needed'), '%Y-%m-%d').date(),
                priority=request.form.get('priority'),
                notes=request.form.get('notes', ''),
                status='pending'
            )
            
            db.session.add(supply_request)
            db.session.flush()  # Get the ID
            
            # Add items
            items_data = request.form.get('items')
            if items_data:
                items = eval(items_data)  # In production, use json.loads with proper validation
                for item in items:
                    supply_item = SupplyItem(
                        request_id=supply_request.id,
                        item_name=item['name'],
                        quantity=float(item['quantity']),
                        unit=item['unit']
                    )
                    db.session.add(supply_item)
            
            db.session.commit()
            
            flash('Supply request submitted successfully!', 'success')
            return redirect(url_for('bakery_supply_requests'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating supply request: {str(e)}', 'error')
    
    return render_template('new_supply_request.html')

# ---------- Supply Officer Routes ----------
@app.route('/supply/dashboard')
@login_required
def supply_dashboard():
    if current_user.role not in ['supply', 'admin']:
        return redirect(url_for('index'))
    
    # Get pending supply requests
    pending_requests = SupplyRequest.query.filter_by(status='pending')\
        .order_by(SupplyRequest.date_needed).all()
    
    # Get recent requests
    recent_requests = SupplyRequest.query\
        .order_by(SupplyRequest.created_at.desc()).limit(10).all()
    
    return render_template('dashboard.html', 
                         pending_requests=pending_requests,
                         recent_requests=recent_requests,
                         user_role='supply')

@app.route('/supply/update_status/<int:request_id>', methods=['POST'])
@login_required
def update_supply_status(request_id):
    if current_user.role not in ['supply', 'admin']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    supply_request = SupplyRequest.query.get_or_404(request_id)
    new_status = request.form.get('status')
    
    if new_status in ['ordered', 'fulfilled', 'cancelled']:
        supply_request.status = new_status
        if new_status == 'fulfilled':
            supply_request.fulfilled_at = datetime.utcnow()
        
        db.session.commit()
        flash(f'Request marked as {new_status}', 'success')
    
    return redirect(url_for('supply_dashboard'))

# ---------- Admin Routes ----------
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    
    # Get statistics
    total_users = User.query.count()
    total_shifts = Shift.query.count()
    total_requests = SupplyRequest.query.count()
    active_workers = User.query.filter_by(role='worker').count()
    
    # Get user counts by role
    admin_count = User.query.filter_by(role='admin').count()
    bakery_count = User.query.filter_by(role='bakery').count()
    worker_count = User.query.filter_by(role='worker').count()
    supply_count = User.query.filter_by(role='supply').count()
    
    # Get all users for the user management table
    all_users = User.query.order_by(User.created_at.desc()).all()
    
    # Get recent activity
    recent_shifts = Shift.query.order_by(Shift.created_at.desc()).limit(5).all()
    recent_requests = SupplyRequest.query.order_by(SupplyRequest.created_at.desc()).limit(5).all()
    
    return render_template('admin.html',
                         total_users=total_users,
                         total_shifts=total_shifts,
                         total_requests=total_requests,
                         active_workers=active_workers,
                         admin_count=admin_count,
                         bakery_count=bakery_count,
                         worker_count=worker_count,
                         supply_count=supply_count,
                         all_users=all_users,
                         recent_shifts=recent_shifts,
                         recent_requests=recent_requests,
                         now=datetime.utcnow())

# ---------- API Endpoints ----------
@app.route('/api/shifts')
def api_shifts():
    upcoming_date = date.today() + timedelta(days=7)
    shifts = Shift.query.filter(
        Shift.date >= date.today(),
        Shift.date <= upcoming_date,
        Shift.status == 'open'
    ).order_by(Shift.date, Shift.start_time).all()
    
    shift_list = []
    for shift in shifts:
        shift_list.append({
            'id': shift.id,
            'date': shift.date.isoformat(),
            'start_time': shift.start_time.strftime('%H:%M'),
            'end_time': shift.end_time.strftime('%H:%M'),
            'workers_needed': shift.workers_needed,
            'workers_booked': shift.workers_booked,
            'wage': shift.wage,
            'spots_available': shift.spots_available(),
            'is_bookable': shift.is_bookable()
        })
    
    return jsonify(shift_list)

@app.route('/api/supply_requests')
@login_required
def api_supply_requests():
    if current_user.role not in ['supply', 'admin', 'bakery']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    requests = SupplyRequest.query.all()
    request_list = []
    
    for req in requests:
        request_list.append({
            'id': req.id,
            'request_number': req.request_number,
            'requester': req.requester.name,
            'date_needed': req.date_needed.isoformat(),
            'priority': req.priority,
            'status': req.status,
            'created_at': req.created_at.isoformat(),
            'items': [{'name': item.item_name, 'quantity': item.quantity, 'unit': item.unit} 
                     for item in req.items]
        })
    
    return jsonify(request_list)

if __name__ == '__main__':
    app.run(debug=True)