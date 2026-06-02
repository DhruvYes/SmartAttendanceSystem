# Hardware-Secured Smart Attendance System 🔐🏫

An automated, secure smart attendance tracking system built fundamentally on **Java Object-Oriented Programming (OOP) principles** and the **Spring Boot framework**. This system prevents proxy attendance by coupling network boundary validation with hardware identity checks.

---

## 🎯 The Problem & Proposed Solution

### The Proxy Attendance Exploitation
In traditional attendance management systems, students can easily share credentials (like login passwords or SAP IDs) to mark attendance for their absent peers (known as marking a "proxy").

### Why Geo-Fencing Failed
Initially, GPS-based Geo-Fencing was considered. However, indoor GPS signals suffer from severe fluctuation (often off by several meters), fail to resolve elevations (e.g., classroom floor numbers), and create major data privacy concerns on student laptops.

### The Faculty-Guided Solution
Under the guidance of our faculty, we shifted to a dual-layered local security strategy:
1. **Local Network Boundary:** The Spring Boot backend runs locally on the faculty's laptop network interface (e.g., a local hotspot). Because of physical range limitations, the client device **must** be present in the classroom to route requests.
2. **Hardware Identity Binding:** During registration, each student's unique **SAP ID** is bound to their personal computer's physical **MAC address**. When attendance is marked, the client application retrieves the physical MAC address of the host machine and validates it against the registered profile. Any mismatch triggers a **Proxy Alert** on the Faculty Dashboard.

---

## 🏗️ Core Architecture & Components

The system is split into three main modules:

1. **Spring Boot Backend (`/backend`):**
   * Configured using Java & Spring Boot.
   * Manages entity records (Students, Timetables, and Logs) using OOP.
   * Interfaces with a **MySQL** database via **JDBC** (Java Database Connectivity) and JPA.
   * Enforces duplicate verification (blocking attempts to mark attendance for the same subject on the same day) and anti-proxy validation.
2. **Student Desktop Portal (`/student-desktop-app`):**
   * Built as an Electron.js standalone application wrapper.
   * Interacts with the local operating system to securely retrieve the physical MAC address.
   * Checks the dynamic timetable and enables the "Mark Attendance" button only when a session is active.
3. **Admin/Faculty Dashboard (`/admin-desktop-app`):**
   * Standalone Electron dashboard designed with a Premium Light Theme interface.
   * Features real-time **Proxy Intercepts** tables (highlighted in warnings/red on breach).
   * Displays attendance data visualizations with `Chart.js` and provides CSV exports for records backup.

---

## ☕ OOP Concepts Applied in Java Backend

* **Classes and Objects:** Real-world entities like `Student`, `AttendanceRecord`, and `Timetable` are mapped directly to Java objects.
* **Encapsulation:** Sensitive properties (e.g., `macAddress`, `sapId`) are declared `private` in Entity models, preventing arbitrary external tampering. Access is strictly controlled through public `getter` and `setter` methods.
* **Abstraction:** Underlying database communication (SQL queries, transaction handling) is abstracted using Spring Data `JpaRepository` interfaces, keeping the API controllers clean.
* **Inheritance & Polymorphism:** Java classes extend generic base repositories and service interfaces to reuse secure lookup/save patterns dynamically.

---

## 🚀 Installation & Setup

### Prerequisites
* **Java:** JDK 17 or higher
* **Node.js:** v18.x or higher
* **Database:** MySQL server running locally (or configured container)

### 1. Starting the Spring Boot Backend
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Configure your database connection in `src/main/resources/application.properties`.
3. Launch the server:
   ```bash
   ./mvnw spring-boot:run
   ```

### 2. Launching the Student Client App
1. Navigate to the student client directory:
   ```bash
   cd student-desktop-app
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the application in development mode:
   ```bash
   npm run dev
   ```

### 3. Launching the Faculty Admin Dashboard
1. Navigate to the admin client directory:
   ```bash
   cd admin-desktop-app
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the dashboard:
   ```bash
   npm run dev
   ```
