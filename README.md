# iORA-UBID

Capstone Project

MEMBERS

- Adi Ezakiel (21956579)
- Mohamed Rafi (21864504)
- Andre Lim (21356412)
- Emir Ihsan Firas (21796571)

Virtual Environment (venv)

- Initialise Django (Activate Environment):

1. Windows:
   venv\Scripts\activate.bat

2. MAC / LINUX:
   source venv/bin/activate

- Install dependencies\
   pip install -r requirements.txt

Run Project\
 python3 manage.py runserver

ubid : contain settings.py to include rest framework\
dashboards : Django app

To run vue application..

CMD

cd iORA/dashboard

npm run dev

RBAC

Style sheet:

1. Login screen/ Create account:

<style>
    body {
      font-family: "Segoe UI", sans-serif;
      background-color: #f8f9fa;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      margin: 0;
      padding: 20px;
      gap: 30px;
    }

    .logo {
      width: 200px;
      max-width: 40%;
    }

    .container { 
      background-color: white;
      padding: 40px 50px;
      border-radius: 25px;
      box-shadow: 0px 4px 15px rgba(0, 0, 0, 0.1);
      width: 100%;
      max-width: 500px;
      box-sizing: border-box;
    }

    @media only screen and (min-width: 768px) {
      .container {
        padding: 50px 60px;
      }
    }

    h1 {
      text-align: center;
      margin-bottom: 2rem;
      margin-top: 0;
      color: #333;
      font-size: 1.8rem;
    }

    .form-group {
      display: flex;
      align-items: center;
      margin-bottom: 20px;
    }

    .field {
      width: 100px;
      text-align: right;
      margin-right: 15px;
      font-size: 0.95rem;
      color: #333;
    }

    .text_field {
      flex: 1;
      padding: 8px 12px;
      border: 1px solid #ccc;
      border-radius: 4px;
      font-size: 0.95rem;
      font-family: "Segoe UI", sans-serif;
    }

    .text_field:focus {
      outline: none;
      border-color: #666;
    }

    .btn-container {
      text-align: center;
      margin-top: 30px;
    }

    .btn {
      padding: 10px 40px;
      border-radius: 5px;
      box-shadow: 0px 2px 10px rgba(0, 0, 0, 0.15);
      border: none;
      background-color: white;
      cursor: pointer;
      font-size: 1rem;
      transition: opacity 0.2s;
    }

    .btn:hover {
      opacity: 0.7;
    }

    a {
      text-decoration: none;
    }
  </style>*/

2. Main style sheet:
