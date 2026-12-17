\# ERP-Based Integrated Student Management System



\## Project Overview



The \*\*ERP-Based Integrated Student Management System\*\* is a web-based application designed to simplify and manage various academic and administrative activities of an educational institution through a centralized platform.



The system provides separate functionalities for students, faculty members, and administrators, helping institutions manage student information, admissions, attendance, examinations, fees, placements, and other academic activities efficiently.



\## Technologies Used



\- \*\*Backend:\*\* Python, Flask

\- \*\*Frontend:\*\* HTML, CSS, JavaScript

\- \*\*Database:\*\* MySQL

\- \*\*ORM:\*\* Flask-SQLAlchemy

\- \*\*Authentication:\*\* Flask-Login

\- \*\*Database Connectivity:\*\* PyMySQL

\- \*\*AI Integration:\*\* Ollama (Llama 3.2)



\## Key Modules



1\. Student Management

2\. Faculty Management

3\. Admission Management

4\. Course and Department Management

5\. Attendance Management

6\. Examination Management

7\. Fee Management

8\. Hostel Management

9\. Placement Management

10\. Scholarship Management

11\. Timetable Management

12\. Complaint Management

13\. Admin Dashboard

14\. Authentication and Role-Based Access

15\. AI-Powered Chatbot



\## Features



\- Role-based access for students, faculty, and administrators.

\- Student registration and profile management.

\- Admission and course management.

\- Attendance tracking.

\- Examination management.

\- Fee records and management.

\- Hostel management.

\- Placement application tracking.

\- Scholarship application and document management.

\- Timetable management.

\- Complaint submission and tracking.

\- AI-powered chatbot integration.

\- Centralized MySQL database.



\## Project Structure



```text

major\_project\_erp\_based/

│

├── app.py

├── config.py

├── extensions.py

├── requirements.txt

├── .gitignore

├── README.md

│

├── models/

├── routes/

├── templates/

├── static/

├── database/

├── tests/

├── utils/

│

├── add\_courses.py

├── add\_sample\_faculty.py

├── check\_courses.py

├── create\_departments\_courses.py

└── create\_users.py

```



\## Installation and Setup



\### 1. Clone the Repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd major\_project\_erp\_based

```



\### 2. Create a Virtual Environment



```bash

python -m venv venv

```



\### 3. Activate Virtual Environment



Windows:



```bash

venv\\Scripts\\activate

```



\### 4. Install Dependencies



```bash

pip install -r requirements.txt

```



\### 5. Configure MySQL Database



\- Install and start MySQL.

\- Create a database named `erp\_student\_db`.

\- Configure the required database credentials and environment variables according to `config.py`.

\- Keep your `.env` file private.



\### 6. Run the Application



```bash

python app.py

```



Open your browser and visit:



```text

http://127.0.0.1:5000

```



\## Database



The application uses MySQL for storing student, faculty, course, attendance, examination, fee, placement, scholarship, and other institutional records.



SQLAlchemy is used for database operations and ORM-based model management.



\## Future Enhancements



\- Improved reporting and analytics.

\- Enhanced chatbot capabilities.

\- Additional automation for administrative activities.

\- Improved user interface and accessibility.



\## Author



\*\*Sudeep Namdev\*\*



B.Tech – Computer Science and Engineering



Shri Vaishnav Vidyapeeth Vishwavidyalaya



