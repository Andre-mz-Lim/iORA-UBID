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

Access System at http://127.0.0.1:8000/

iORA (Intelligent Operational Reporting & Analytics) is a web-based analytics dashboard system built with Django and Chart.js that enables organizations to upload Excel datasets and generate interactive operational insights.

The system supports role-based access, dynamic dashboards, data filtering, and searchable summaries, allowing users to monitor performance metrics across multiple business domains.



KEY FEATURES

- Authentication & Role Management

Secure login system

Admin and standard user roles

Session-based access control

- Dynamic Dashboards

Upload Excel files per dashboard

Automatic data transformation and validation

Interactive charts using Chart.js

- Flexible Time Aggregation

Monthly

Quarterly

Yearly

- Advanced Search

Order ID lookup (Dashboard 2)

SKU & Item Name search (Dashboard 4)

- Cloud Storage Integration

AWS S3 used for Excel file storage

Secure download for admins

- User Profile Management

Editable profile information

Avatar upload with default fallback image




DASHBOARD SUMMARY 

Dashboard 1 – Financial Health

Revenue

Net Profit

Profit Margin

Customer Acquisition Cost (CAC)


Dashboard 2 – Order-to-Deliver Cycle

Purchase Order Date

Shipment Delivery Date

Lead Time (Days)

Order ID search (no long tables shown by default)


Dashboard 3 – Inventory Turnover

COGS

Beginning & Ending Inventory

Inventory Turnover Ratio


Dashboard 4 – Demand-Supply Matching

Product SKU

Item Name (clothing products)

Total Demand

Total Supply

Service Level (%)

SKU / Item Name search

Stockout period detection


Dashboard 5 – Cost & Productivity

Revenue vs Salary cost

Labor cost percentage

Department-level analysis


Dashboard 6 - Marketing

Total Impressions

Total Clicks

Total Conversions

Overall CTR

Conversion Rate

Total Campaigns 

Best Channel/Objective

Compare performance by marketing channel/campaign objective

Monthly performance trends

Compare top performing campaigns


Dashboard 7 – Sales Productivity

Sales per square foot

Sales per employee

Transaction efficiency

Outlet performance heatmaps

Dashboard 8 - Core / Executive HR

Headcount

Average Age

Total Salary

Turnover Rate

Absenteeism Rate

Hired vs Left (by Month)



- FILE UPLOAD RULES

Each dashboard accepts Excel (.xlsx) files

Files are uploaded and stored in dashboard-specific folders on S3

Column names are flexible but must match required fields

Errors are shown clearly if columns are missing



- PROFILE IMAGE HANDLING

Users can upload JPEG or PNG avatars

If no avatar exists:

A default static image is displayed

Header avatar and profile page avatar stay synchronized