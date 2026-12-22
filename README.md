Problem Statement 2 – RepairTrack
Electronics Repair & Service Management System

Problem Background

Electronics service centres receive devices such as mobile phones, laptops, tablets, and household appliances for diagnosis and repair. They must maintain customer details, device information, reported faults, technician assignments, spare-parts inventory, repair status, and billing records.

Manual tracking can result in misplaced service requests, delays in repair, incorrect spare-part usage, and difficulty identifying recurring faults. Service managers need to monitor turnaround time, technician workload, repair costs, and customer satisfaction.

Develop a RepairTrack – Electronics Repair & Service Management System using Python to manage customers, devices, service requests, technicians, spare parts, repair activities, and bills.

The application should be menu-driven and executable through Python IDLE. Device and repair information may be entered manually or loaded from sample CSV/JSON files.
A. Customer, Device and Technician Management
The system should allow the service-centre administrator to:
1. Register customers with Customer ID, Name, Contact Number, Email ID, and Address.
2. Maintain device details such as Device ID, Customer ID, Device Type, Brand, Model, Serial Number, and Purchase Date.
3. Maintain technician details such as Technician ID, Name, Specialization, Contact Number, and Availability.
4. Add, display, search, update, and delete customer, device, and technician records.
5. Search devices using Device ID, Serial Number, Customer ID, or Device Type.
6. Assign technicians based on device type and specialization.
B. Service Request, Repair and Billing Management
The system should allow service staff to:
1. Create a service request with Service ID, Device ID, Reported Date, Fault Description, Priority, and Service Status.
2. Record diagnosis details, estimated repair cost, assigned technician, and expected completion date.
3. Update repair status as Received, Diagnosed, Awaiting Parts, In Progress, Completed, or Delivered.
4. Maintain spare-part details such as Part ID, Part Name, Unit Price, Available Quantity, and Reorder Level.
5. Record parts used for each repair and automatically reduce available spare-part quantity.
6. Calculate labour charges, spare-part cost, applicable tax, and final service bill.
7. Record customer approval or rejection of the repair estimate.
8. Generate a service receipt containing device, fault, technician, repair, parts, and billing details.
C. Service and Technician Analytics
The system should generate the following analytical information:
1. Calculate the total number of service requests received, completed, pending, and cancelled.
2. Identify the most frequently reported device faults and device categories.
3. Calculate average repair turnaround time for each device category.
4. Identify technicians handling the highest number of completed repairs.
5. Calculate total revenue from labour charges and spare-part sales.
6. Identify spare parts with low stock and parts used most frequently.
7. Calculate average repair cost by device type and brand.
8. Identify service requests that exceeded their expected completion dates.
D. Reports and Data Management
The system should provide:
1. Save customer, device, technician, and spare-part details in CSV files.
2. Store service requests, repair updates, and part-usage transactions in JSON or CSV files.
3. Load previously saved records when the application starts.
4. Generate customer-wise service history and device-wise repair reports.
5. Generate technician workload, pending service, spare-part consumption, and revenue reports.
6. Generate an overall service-centre summary containing requests received, repairs completed, pending repairs, parts used, and revenue.
Conditions:
- A service request must reference a registered customer device.
- Spare-part quantity cannot become negative.
- A repair should not be marked Completed until the required repair details are recorded.
- Cancelled requests should be excluded from completed-repair analytics.
Expected Outcome
A functional Python-based service-centre application that manages device repairs, technician assignments, spare-part inventory, billing, repair turnaround, and service performance analytics.
