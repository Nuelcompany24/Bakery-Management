from app import app
from models import db, User, Shift, SupplyRequest, SupplyItem
from datetime import datetime, time, date, timedelta
import random

import sys
import os

# Add the subdirectory to the search path
sys.path.append(os.path.join(os.path.dirname(__file__), 'bakery-coordination-system'))

with app.app_context():
    # Drop all tables and recreate
    db.drop_all()
    db.create_all()
    
    # Create default admin user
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
    
    # Now create sample shifts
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
    request = SupplyRequest(
        request_number=f"REQ{random.randint(1000, 9999)}",
        requested_by_id=bakery_user.id,
        date_needed=date.today() + timedelta(days=2),
        priority='normal',
        status='pending'
    )
    db.session.add(request)
    db.session.flush()
    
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
    
    print("Database initialized successfully!")
    print("\nDemo Credentials:")
    print("Admin: admin@bakery.com / admin123")
    print("Bakery: bakery@example.com / bakery123")
    print("Supply: supply@example.com / supply123")
    print("Worker: worker@example.com / worker123")