CREATE TABLE Company (
    Name VARCHAR(100) PRIMARY KEY,
    Location VARCHAR(100)
);

CREATE TABLE Department (
    Department_ID INT PRIMARY KEY,
    Department_name VARCHAR(100),
    Company_Name VARCHAR(100),
    FOREIGN KEY (Company_Name) REFERENCES Company(Name)
);

CREATE TABLE Employee (
    Employee_ID INT PRIMARY KEY,
    Name VARCHAR(100),
    Date_of_birth DATE,
    Nationality VARCHAR(50),
    Department_ID INT,
    Joined_date DATE,
    Contact_number VARCHAR(20),
    Email VARCHAR(100),
    Employment_type VARCHAR(50),
    Monthly_salary DECIMAL(10,2),
    Leave_Balance INT,
    FOREIGN KEY (Department_ID) REFERENCES Department(Department_ID)
);

CREATE TABLE Permissions (
    Permission_ID INT PRIMARY KEY,
    Employee_ID INT,
    Permissions_type VARCHAR(50),
    FOREIGN KEY (Employee_ID) REFERENCES Employee(Employee_ID)
);

CREATE TABLE Hours (
    Employee_ID INT,
    Date DATE,
    Number_of_hours INT,
    Number_of_overtime_hours INT,
    PRIMARY KEY (Employee_ID, Date),
    FOREIGN KEY (Employee_ID) REFERENCES Employee(Employee_ID)
);

CREATE TABLE Commission (
    Commission_ID INT PRIMARY KEY,
    Staff_position VARCHAR(50),
    Commission_amount DECIMAL(10,2),
    Employee_ID INT,
    Department_ID INT,
    Time DATE,
    FOREIGN KEY (Employee_ID) REFERENCES Employee(Employee_ID),
    FOREIGN KEY (Department_ID) REFERENCES Department(Department_ID)
);

CREATE TABLE Leave_applications (
    Leave_ID INT PRIMARY KEY,
    Employee_ID INT,
    Approval_status VARCHAR(20),
    Approved_by VARCHAR(100),
    Date DATE,
    FOREIGN KEY (Employee_ID) REFERENCES Employee(Employee_ID)
);