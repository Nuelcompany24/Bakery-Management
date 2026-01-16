from models import db
from models import User, Shift, SupplyRequest, SupplyItem
from datetime import datetime, time, date, timedelta

def init_db(app):
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        
        # Create default admin user if not exists
        if not User.query.filter_by(email='admin@bakery.com').first():
            admin = User(
                email='admin@bakery.com',
                name='Admin User',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Create sample bakery personnel
            bakery_user = User(
                email='bakery@example.com',
                name='Bakery Manager',
                role='bakery'
            )
            bakery_user.set_password('bakery123')
            db.session.add(bakery_user)
            
            # Create sample supply officer
            supply_user = User(
                email='supply@example.com',
                name='Supply Officer',
                role='supply'
            )
            supply_user.set_password('supply123')
            db.session.add(supply_user)
            
            # Create sample worker
            worker_user = User(
                email='worker@example.com',
                name='Sample Worker',
                role='worker',
                skills='Dough preparation, baking',
                availability='morning,weekend'
            )
            worker_user.set_password('worker123')
            db.session.add(worker_user)
            
            # Commit to get IDs
            db.session.commit()
            
            # Now create sample shifts using the committed users
            tomorrow = date.today() + timedelta(days=1)
            shift1 = Shift(
                date=tomorrow,
                start_time=time(6, 0),
                end_time=time(10, 0),
                workers_needed=2,
                wage=18.50,
                posted_by_id=bakery_user.id
            )
            db.session.add(shift1)
            
            shift2 = Shift(
                date=tomorrow + timedelta(days=1),
                start_time=time(5, 0),
                end_time=time(9, 0),
                workers_needed=1,
                wage=20.00,
                posted_by_id=bakery_user.id
            )
            db.session.add(shift2)
            
            # Create sample supply request
            import random
            request = SupplyRequest(
                request_number=f"REQ{random.randint(1000, 9999)}",
                requested_by_id=bakery_user.id,
                date_needed=date.today() + timedelta(days=2),
                priority='normal',
                status='pending'
            )
            db.session.add(request)
            db.session.flush()  # Get the ID without committing
            
            # Create supply items
            item1 = SupplyItem(
                request_id=request.id,
                item_name='Flour',
                quantity=50.0,
                unit='kg'
            )
            db.session.add(item1)
            
            item2 = SupplyItem(
                request_id=request.id,
                item_name='Sugar',
                quantity=25.0,
                unit='kg'
            )
            db.session.add(item2)
            
            db.session.commit()