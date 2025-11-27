from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from models import db, Customer, ServiceRequest, Bill
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'madhanmac_secret_key' # Change this in production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///madhanmac.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# db.init_app(app) - already called above

# Create tables within app context
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        phone = request.form.get('phone')
        vehicle_name = request.form.get('vehicle_name')
        reg_number = request.form.get('reg_number')

        # Simple validation
        if not phone or not vehicle_name or not reg_number:
            return render_template('login.html', error="All fields are required")

        # Store in session
        session['user'] = {
            'phone': phone,
            'vehicle_name': vehicle_name,
            'reg_number': reg_number
        }

        # Check if customer exists, else create (or handle in service submission)
        # For now, just proceed to services
        return redirect(url_for('services'))

    return render_template('login.html')

@app.route('/services')
def services():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('services.html', user=session['user'])

@app.route('/payment', methods=['GET', 'POST'])
def payment():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        services = request.form.getlist('services')
        total_cost = request.form.get('total_cost')
        
        # Store in session to pass to next step
        session['order'] = {
            'services': services,
            'total_cost': total_cost
        }
        
        return render_template('payment.html', services=services, total_cost=total_cost)
    
    return redirect(url_for('services'))

@app.route('/generate_bill', methods=['POST'])
def generate_bill():
    if 'user' not in session or 'order' not in session:
        return redirect(url_for('login'))
        
    user_data = session['user']
    order_data = session['order']
    advance_paid = True if request.form.get('advance_paid') == 'yes' else False
    
    # 1. Save Customer
    customer = Customer(
        phone=user_data['phone'],
        vehicle_name=user_data['vehicle_name'],
        reg_number=user_data['reg_number']
    )
    db.session.add(customer)
    db.session.commit()
    
    # 2. Save Service Request
    import json
    service_request = ServiceRequest(
        customer_id=customer.id,
        services_json=json.dumps(order_data['services']),
        total_cost=float(order_data['total_cost']),
        advance_paid=advance_paid,
        status='Completed'
    )
    db.session.add(service_request)
    db.session.commit()
    
    # 3. Generate Bill
    import uuid
    bill_num = f"BILL-{uuid.uuid4().hex[:8].upper()}"
    bill = Bill(
        service_request_id=service_request.id,
        bill_number=bill_num
    )
    db.session.add(bill)
    db.session.commit()
    
    # Mock SMS/WhatsApp
    print(f"Sending SMS to {customer.phone}: Bill {bill_num} generated.")
    print(f"Sending WhatsApp to Owner: New bill {bill_num} for {customer.vehicle_name}.")
    
    return render_template('bill.html', 
                           customer=customer, 
                           service_request=service_request, 
                           bill=bill, 
                           services=order_data['services'])

@app.route('/bill')
def bill_view():
    # Placeholder if accessed directly, redirect to home
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
