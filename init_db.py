import mysql.connector
from config import DB_CONFIG

conn = mysql.connector.connect(
    host=DB_CONFIG['host'],
    user=DB_CONFIG['user'],
    password=DB_CONFIG['password']
)

cursor = conn.cursor()

cursor.execute("CREATE DATABASE IF NOT EXISTS smart_waste_db;")
cursor.execute("USE smart_waste_db;")


cursor.execute("""
CREATE TABLE IF NOT EXISTS locations(
id INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(255)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INT AUTO_INCREMENT PRIMARY KEY,
full_name VARCHAR(255),
username VARCHAR(255) UNIQUE,
password VARCHAR(255),
house_no VARCHAR(100),
location_id INT,
FOREIGN KEY(location_id) REFERENCES locations(id)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS workers(
id INT AUTO_INCREMENT PRIMARY KEY,
full_name VARCHAR(255),
username VARCHAR(255) UNIQUE,
password VARCHAR(255)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS pickup_requests(
id INT AUTO_INCREMENT PRIMARY KEY,
user_id INT,
worker_id INT,
priority ENUM('urgent','soon'),
instructions TEXT,
status ENUM('pending','completed') DEFAULT 'pending',
preferred_time DATETIME,
requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
completed_at TIMESTAMP NULL,
FOREIGN KEY(user_id) REFERENCES users(id),
FOREIGN KEY(worker_id) REFERENCES workers(id)
);
""")

cursor.execute("INSERT INTO locations(name) VALUES ('Downtown'),('Eastside'),('Westside'),('Northside'),('Southside');")

conn.commit()
cursor.close()
conn.close()

print("Database initialized successfully!")
