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

# iORA – Unified Business Intelligence Dashboard

## Overview
**iORA (Unified Business Intelligence Dashboard)** is a web-based analytics dashboard system built with **Django** and **Chart.js** that enables organisations to upload Excel datasets and generate interactive operational insights.

The system supports **role-based access**, **dynamic dashboards**, **data filtering**, and **searchable summaries**, allowing users to monitor performance metrics across multiple business domains.

-----------------------------------------------------------------------------------------------------------------------------------------------

## Key Features

- **Authentication & Role Management**
  - Secure login system
  - Admin and standard user roles
  - Session-based access control

- **Dynamic Dashboards**
  - Upload Excel files per dashboard
  - Automatic data transformation and validation
  - Interactive charts using Chart.js

- **Flexible Time Aggregation**
  - Monthly / Quarterly / Yearly (where applicable)

- **Advanced Search**
  - Order ID lookup (Dashboard 2)
  - SKU & Item Name search (Dashboard 4)

- **Cloud Storage Integration**
  - AWS S3 used for Excel file storage
  - Secure download for admins

- **User Profile Management**
  - Editable profile information
  - Avatar upload with default fallback image

-----------------------------------------------------------------------------------------------------------------------------------------------

## System Architecture

### Tech Stack
| Layer | Technology |
|------|------------|
| Backend | Django |
| Frontend | Django Templates + Chart.js |
| Database | MySQL (AWS RDS compatible) |
| Storage | AWS S3 |
| Authentication | Django Auth |

-----------------------------------------------------------------------------------------------------------------------------------------------

## Dashboard Summary

### Dashboard 1 – Financial Health
- Revenue
- Net Profit
- Profit Margin
- Customer Acquisition Cost (CAC)

### Dashboard 2 – Order-to-Deliver Cycle
- Purchase Order Date
- Shipment Delivery Date
- Lead Time (Days)
- Order ID search (table hidden unless searched)

### Dashboard 3 – Inventory Turnover
- COGS
- Beginning & Ending Inventory
- Inventory Turnover Ratio

### Dashboard 4 – Demand-Supply Matching
- Product SKU
- Item Name (clothing products)
- Total Demand
- Total Supply
- Service Level (%)
- SKU / Item Name search
- Stockout period detection

### Dashboard 5 – Cost & Productivity
- Revenue vs Salary cost
- Labor cost percentage
- Department-level analysis

### Dashboard 6 – Marketing
- Total Impressions
- Total Clicks
- Total Conversions
- Overall CTR
- Conversion Rate
- Total Campaigns 
- Best Channel/Objective
- Performance by Marketing Channel/Campaign Objective
- Monthly Performance Trends
- Top 5 Performing Campaigns

### Dashboard 7 – Sales Productivity & Efficiency
- Sales per square foot
- Sales per employee
- Transaction efficiency
- Outlet-level performance
- Heatmaps and trend charts

### Dashboard 8 – Core/Executive HR
- Headcount
- Average Age
- Total Salary
- Turnover Rate
- Absenteeism Rate
- Hired vs Left (by Month)

-----------------------------------------------------------------------------------------------------------------------------------------------

## File Upload Rules
- Dashboards accept **Excel (.xlsx)** files (where enabled)
- Files are stored in **dashboard-specific folders** on AWS S3
- Column names are flexible but must match required fields
- Clear error messages are shown for missing or invalid columns

-----------------------------------------------------------------------------------------------------------------------------------------------

## Search Behavior

### Dashboard 2 – Order Lookup
- Search by **Order ID**
- Order table is hidden until a search is performed

### Dashboard 4 – SKU Lookup
- Search by:
  - Product SKU
  - Item Name
- If no match is found:
  > “No result found for ‘search term’”

-----------------------------------------------------------------------------------------------------------------------------------------------

## Profile Image Handling
- Users can upload JPEG or PNG avatars
- If no avatar exists:
  - A default static profile image is shown
- Header avatar and profile page avatar remain synchronized

-----------------------------------------------------------------------------------------------------------------------------------------------

# iORA – User Manual

## 1. Introduction

iORA is a web-based analytics system that allows users to upload Excel datasets and view interactive dashboards for operational analysis.  
This manual explains how to **log in**, **navigate dashboards**, **upload data**, **use filters**, and **search for records**.

-----------------------------------------------------------------------------------------------------------------------------------------------

## 2. System Access

### 2.1 Supported Browsers
- Google Chrome (recommended)
- Microsoft Edge
- Mozilla Firefox

-----------------------------------------------------------------------------------------------------------------------------------------------

## 3. Login & Authentication

### 3.1 Login
1. Open the system URL in your browser.
2. Enter your **Staff ID** and **Password**.
3. Click **Login**.

If credentials are correct, you will be redirected to the **Main Page**.

### 3.2 Logout
- Click **← Logout** in the side menu.
- Confirm when prompted.

-----------------------------------------------------------------------------------------------------------------------------------------------

## 4. User Roles

### 4.1 Admin
Admins can:
- Upload Excel files
- Download datasets
- Access all dashboards
- Manage user accounts

### 4.2 Standard User
Standard users can:
- View dashboards
- Apply filters
- Perform searches
- View charts and KPIs

-----------------------------------------------------------------------------------------------------------------------------------------------

## 5. Main Page

After logging in, the **Main Page** displays:
- Navigation menu
- Recently accessed dashboards
- Upload options (Admin only)

Use the side menu to navigate between dashboards.

-----------------------------------------------------------------------------------------------------------------------------------------------

## 6. Dashboard Navigation

Dashboards are listed in the left navigation menu:
- Dashboard 1 – Financial Health
- Dashboard 2 – Order-to-Deliver Cycle
- Dashboard 3 – Inventory Turnover
- Dashboard 4 – Demand-Supply Matching
- Dashboard 5 – Cost & Productivity
- Dashboard 6 – Marketing
- Dashboard 7 – Sales Productivity
- Dashboard 8 – Core / Executive HR

-----------------------------------------------------------------------------------------------------------------------------------------------

## 7. File Upload (Admin Only)

1. Go to **Main Page**
2. Select a dashboard from the upload dropdown
3. Choose an Excel (.xlsx) file
4. Click **Upload**

✔ The file is stored securely in AWS S3  
✔ The latest file is automatically used in dashboards

-----------------------------------------------------------------------------------------------------------------------------------------------

## 8. Dashboard Features

### 8.1 Dashboard 1 – Financial Health
Displays:
- Revenue
- Net Profit
- Profit Margin
- Customer Acquisition Cost (CAC)

Filters:
- Year
- Recent months

Charts update automatically when filters change.

-----------------------------------------------------------------------------------------------------------------------------------------------

### 8.2 Dashboard 2 – Order-to-Deliver Cycle

KPIs:
- Total Orders
- Average Lead Time
- Fastest Period
- Slowest Period

Chart:
- Average Lead Time vs Order Count

#### Order Search
- Enter an **Order ID** in the search box
- Results appear only after searching
- The table is hidden by default to reduce clutter

If no match:
> “No orders found matching ‘Order ID’”

-----------------------------------------------------------------------------------------------------------------------------------------------

### 8.3 Dashboard 3 – Inventory Turnover

Displays:
- Cost of Goods Sold (COGS)
- Average Inventory
- Inventory Turnover Ratio

Used to evaluate inventory efficiency.

-----------------------------------------------------------------------------------------------------------------------------------------------

### 8.4 Dashboard 4 – Demand-Supply Matching

KPIs:
- Total Demand
- Total Supply
- Overall Service Level
- Stockout Periods

Charts:
- Demand vs Supply over time
- Service Level trend

#### SKU Search
- Search by **Product SKU** or **Item Name**
- SKU summary table only appears after searching

If no match:
> “No result found for ‘search term’”

-----------------------------------------------------------------------------------------------------------------------------------------------

### 8.5 Dashboard 5 – Cost & Productivity

Displays:
- Revenue vs Salary costs
- Labor cost percentage
- Department-level performance

Used to evaluate operational efficiency.

-----------------------------------------------------------------------------------------------------------------------------------------------

### 8.6 Dashboard 6 – Marketing

Used to evaluate performances of various marketing campaigns and its KPIs.

-----------------------------------------------------------------------------------------------------------------------------------------------

### 8.7 Dashboard 7 – Sales Productivity & Efficiency

Displays:
- Sales per square foot
- Sales per employee
- Transactions per day
- Outlet-level performance

Includes:
- Heatmaps
- Trend charts
- Performance comparisons

-----------------------------------------------------------------------------------------------------------------------------------------------

### 8.8 Dashboard 8 – Core/Executive HR

Used to evaluate employee data

-----------------------------------------------------------------------------------------------------------------------------------------------

## 9. Filters & Controls

### 9.1 Time Aggregation
Where available, users can select:
- Monthly
- Quarterly
- Yearly

Charts and KPIs update automatically.

### 9.2 Dataset Selection (Admin)
Admins can:
- Switch between uploaded datasets
- Download selected datasets

-----------------------------------------------------------------------------------------------------------------------------------------------

## 10. Profile Management

### 10.1 View Profile
- Click **Profile** from the side menu

### 10.2 Update Profile
Users can update:
- Name
- Email
- Contact
- Address
- Password

### 10.3 Profile Image
- Upload JPEG or PNG images
- If no image is uploaded, a **default avatar** is shown
- Profile image appears consistently across all dashboards

-----------------------------------------------------------------------------------------------------------------------------------------------

## 11. Error Messages

The system provides clear messages such as:
- Missing Excel columns
- Invalid file format
- No search results
- Permission denied

Errors appear as pop-up alerts at the top-right of the screen.

-----------------------------------------------------------------------------------------------------------------------------------------------

## 12. Best Practices

- Ensure Excel column headers match required fields
- Use filters instead of uploading multiple files
- Perform searches to avoid viewing large tables
- Logout after use on shared devices

-----------------------------------------------------------------------------------------------------------------------------------------------

## 13. Support & Maintenance

For issues:
- Contact system administrator
- Check error messages displayed in the dashboard
- Verify Excel file structure before upload

-----------------------------------------------------------------------------------------------------------------------------------------------

## 14. Conclusion

This system provides an intuitive and powerful way to analyze operational data using interactive dashboards, secure uploads, and advanced filtering.

The system is designed to be:
- User-friendly
- Scalable
- Easily extendable for future dashboards