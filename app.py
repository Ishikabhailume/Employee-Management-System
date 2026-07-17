from flask import Flask, request, jsonify, render_template, redirect
from config import Config
from models import db, Employee, User

app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')



# -------------------- POST API --------------------
@app.route('/signup', methods=['POST'])
def signup():

    username = request.form['username']
    email = request.form['email']
    password = request.form['password']

    existing_user = User.query.filter_by(
        email=email
    ).first()

    if existing_user:
        return "User already exists"

    new_user = User(
        username=username,
        email=email,
        password=password
    )

    db.session.add(new_user)
    db.session.commit()

    return "Signup Successful"

@app.route('/login', methods=['POST'])
def login():

    username = request.form['username']
    password = request.form['password']

    user = User.query.filter_by(
        username=username,
        password=password
    ).first()

    if user:
         return redirect('/dashboard')

    return "Invalid Username or Password"

@app.route('/logout', methods=['POST'])
def logout():

    return redirect('/')

@app.route('/employee', methods=['POST'])
def add_employee():

    data = request.get_json()

    emp = Employee(
        name=data['name'],
        age=data['age'],
        email=data['email'],
        department=data['department'],
        city=data['city'],
        salary=data['salary']
    )
    db.session.add(emp)
    db.session.commit()

    return jsonify({"message": "Employee Added Successfully"}), 201



# -------------------- GET ALL API --------------------

@app.route('/employee/<int:id>', methods=['GET'])
def get_employee(id):

    employee = Employee.query.get(id)

    if employee:
        return jsonify(employee.to_dict())

    return jsonify({"message": "Employee Not Found"}), 404

@app.route('/employee/search/name', methods=['GET'])
def search_by_name():

    name = request.args.get('name')

    employees = Employee.query.filter(
        Employee.name.ilike(f"%{name}%")
    ).all()

    return jsonify([emp.to_dict() for emp in employees])

@app.route('/employee/search/email', methods=['GET'])
def search_by_email():

    email = request.args.get('email')

    employees = Employee.query.filter(
        Employee.email.ilike(f"%{email}%")
    ).all()

    return jsonify([emp.to_dict() for emp in employees])

@app.route('/employee/search/department', methods=['GET'])
def search_by_department():

    department = request.args.get('department')

    employees = Employee.query.filter(
        Employee.department.ilike(f"%{department}%")
    ).all()

    return jsonify([emp.to_dict() for emp in employees])

@app.route('/employee/search/city', methods=['GET'])
def search_by_city():

    city = request.args.get('city')

    employees = Employee.query.filter(
        Employee.city.ilike(f"%{city}%")
    ).all()

    return jsonify([emp.to_dict() for emp in employees])

@app.route('/employees', methods=['GET'])
def get_employees_pagination():

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)

    sort_by = request.args.get('sort_by', 'id')
    order = request.args.get('order', 'asc')

    query = Employee.query

    if hasattr(Employee, sort_by):
        column = getattr(Employee, sort_by)

        if order == 'desc':
            query = query.order_by(column.desc())
        else:
            query = query.order_by(column.asc())

    employees = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return jsonify({
        "total_records": employees.total,
        "total_pages": employees.pages,
        "current_page": employees.page,
        "employees": [emp.to_dict() for emp in employees.items]
    })

# -------------------- UPDATE API --------------------

@app.route('/employee/<int:id>', methods=['PUT'])
def update_employee(id):

    employee = Employee.query.get(id)

    if employee:

        data = request.get_json()
        print(data)

        employee.name = data['name']
        employee.age = data['age']
        employee.email = data['email']
        employee.department = data['department']
        employee.city = data['city']
        employee.salary = data['salary']

        db.session.commit()

        return jsonify({"message": "Employee Updated Successfully"})

    return jsonify({"message": "Employee Not Found"}), 404


# -------------------- DELETE API --------------------

@app.route('/employee/<int:id>', methods=['DELETE'])
def delete_employee(id):

    employee = Employee.query.get(id)

    if employee:

        db.session.delete(employee)
        db.session.commit()

        return jsonify({"message": "Employee Deleted Successfully"})

    return jsonify({"message": "Employee Not Found"}), 404


if __name__ == "__main__":
    app.run(debug=True)