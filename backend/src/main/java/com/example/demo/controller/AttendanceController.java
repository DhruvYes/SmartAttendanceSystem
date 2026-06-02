package com.example.demo.controller;

import org.springframework.web.bind.annotation.*;
import org.springframework.beans.factory.annotation.Autowired;
import com.example.demo.model.Student;
import com.example.demo.model.Timetable;
import com.example.demo.repository.StudentRepository;
import com.example.demo.repository.TimetableRepository;
import jakarta.servlet.http.HttpServletRequest;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.InetAddress;
import java.net.NetworkInterface;
import java.time.LocalDateTime;
import java.util.Enumeration;
import java.util.List;
import java.util.HashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

@RestController
@CrossOrigin("*")
public class AttendanceController {

    @Autowired
    private StudentRepository repo;

    @Autowired
    private TimetableRepository timeRepo;

    // Helper to find student by MAC in either colon or dash format
    private List<Student> findStudentByMac(String mac) {
        if (mac == null || mac.trim().isEmpty()) {
            return java.util.Collections.emptyList();
        }
        String clean = mac.trim().toLowerCase();
        String withColons = clean.replace("-", ":");
        String withDashes = clean.replace(":", "-");
        
        List<Student> list = repo.findByMac(withColons);
        if (list.isEmpty() && !withDashes.equals(withColons)) {
            list = repo.findByMac(withDashes);
        }
        return list;
    }

    // ✅ REGISTER STUDENT
    @PostMapping("/register")
    public String register(@RequestBody Student student) {
        if (student.getName() == null || student.getName().trim().isEmpty()) {
            return "Error: Student Name is required";
        }
        if (student.getMac() == null || student.getMac().trim().isEmpty()) {
            return "Error: MAC Address is required";
        }
        if (student.getSapId() == null || student.getSapId().trim().isEmpty()) {
            return "Error: SAP ID is required";
        }

        String mac = student.getMac().trim().toLowerCase();
        String sapId = student.getSapId().trim();

        // Check if MAC is currently registered to any active student
        List<Student> existingByMac = findStudentByMac(mac);
        boolean isMacRegistered = false;
        for (Student s : existingByMac) {
            if ("REGISTERED".equals(s.getStatus())) {
                isMacRegistered = true;
                break;
            }
        }
        if (isMacRegistered) {
            return "Error: MAC already registered";
        }

        // Check if SAP ID is currently registered to any active student
        List<Student> existingBySap = repo.findBySapId(sapId);
        boolean isSapRegistered = false;
        for (Student s : existingBySap) {
            if ("REGISTERED".equals(s.getStatus())) {
                isSapRegistered = true;
                break;
            }
        }
        if (isSapRegistered) {
            return "Error: SAP ID already registered";
        }

        student.setMac(mac);
        student.setSapId(sapId);
        student.setStatus("REGISTERED");
        student.setTimestamp(LocalDateTime.now().toString());

        repo.save(student);

        return "Student Registered Successfully";
    }

    // ✅ GET STUDENT BY SAP ID
    @GetMapping("/student/{sapId}")
    public Student getStudentBySap(@PathVariable String sapId) {
        List<Student> list = repo.findBySapId(sapId);
        if (!list.isEmpty()) {
            // Find and return the active registration entry
            for (Student s : list) {
                if ("REGISTERED".equals(s.getStatus())) return s;
            }
        }
        return null;
    }

    // ✅ MARK ATTENDANCE (WITH PROXY DETECTION & SUBNET CHECK)
    @PostMapping("/mark")
    public String mark(@RequestBody Student student, HttpServletRequest request) {

        String clientIp = request.getRemoteAddr();
        String serverIp = request.getLocalAddr();
        System.out.println("Incoming attendance mark request. Client IP: " + clientIp + ", Server IP (received on): " + serverIp);

        if (!isSameSubnet(serverIp, clientIp)) {
            return "❌ Network Mismatch: You are not connected to the teacher's local network (Teacher: " + serverIp + ", You: " + clientIp + ").";
        }

        if (student.getMac() == null || student.getMac().trim().isEmpty()) {
            return "Error: MAC address is missing from the request.";
        }

        String mac = student.getMac().trim().toLowerCase();
        String attemptedSapId = student.getSapId(); // The SAP ID logged into the portal

        List<Student> list = findStudentByMac(mac);

        Student baseByMac = null;
        for (Student s : list) {
            if ("REGISTERED".equals(s.getStatus())) {
                baseByMac = s;
                break;
            }
        }

        if (baseByMac == null) {
            return "MAC not registered";
        }

        // Security Cross-Check for Proxy Mismatch
        if (attemptedSapId != null && !attemptedSapId.trim().isEmpty() && !attemptedSapId.equals(baseByMac.getSapId())) {
            
            // Find victim name for the log
            List<Student> victimList = repo.findBySapId(attemptedSapId);
            String victimName = "Unknown Student";
            if (!victimList.isEmpty()) {
                for (Student v : victimList) {
                    if ("REGISTERED".equals(v.getStatus())) {
                        victimName = v.getName();
                        break;
                    }
                }
                if (victimName.equals("Unknown Student")) victimName = victimList.get(0).getName();
            }

            Student proxyEntry = new Student();
            proxyEntry.setMac(mac);
            // Log shows: Offender (Proxy for Victim)
            proxyEntry.setName(baseByMac.getName() + " (Proxy for " + victimName + ")");
            proxyEntry.setEmail(baseByMac.getEmail());
            proxyEntry.setSapId(attemptedSapId);
            proxyEntry.setYear(baseByMac.getYear());
            proxyEntry.setSubject(student.getSubject() != null ? student.getSubject() : "Unknown");
            proxyEntry.setStatus("PROXY");
            proxyEntry.setTimestamp(LocalDateTime.now().toString());

            repo.save(proxyEntry);

            return "🚨 PROXY DETECTED 🚨\nYou cannot mark attendance for someone else!";
        }

        // Prevent Duplicate Attendance for the same subject on the same day
        String todayDate = LocalDateTime.now().toString().substring(0, 10); // Extract "YYYY-MM-DD"
        String activeSub = student.getSubject() != null ? student.getSubject().trim() : (baseByMac.getSubject() != null ? baseByMac.getSubject().trim() : "");
        
        System.out.println("Checking duplicates for MAC: " + mac + " Date: " + todayDate + " Subject: " + activeSub);
        
        for (Student s : list) {
            if ("Present".equalsIgnoreCase(s.getStatus())) {
                String recordSub = s.getSubject() != null ? s.getSubject().trim() : "";
                if (activeSub.equalsIgnoreCase(recordSub)) {
                    if (s.getTimestamp() != null && s.getTimestamp().contains(todayDate)) {
                        System.out.println("Duplicate found! Blocking.");
                        return "⚠️ Already Marked! You have already marked attendance for " + activeSub + " today.";
                    }
                }
            }
        }

        // Normal Attendance Marking
        Student entry = new Student();
        entry.setMac(baseByMac.getMac());
        entry.setName(baseByMac.getName());
        entry.setEmail(baseByMac.getEmail());
        entry.setSapId(baseByMac.getSapId());
        entry.setYear(baseByMac.getYear());
        
        // Take dynamic subject from request
        entry.setSubject(activeSub);
        
        entry.setStatus("Present");
        entry.setTimestamp(LocalDateTime.now().toString());

        repo.save(entry);

        return baseByMac.getName() + " marked Present for " + entry.getSubject();
    }

    // ✅ GET ALL RECORDS
    @GetMapping("/records")
    public List<Student> records() {
        return repo.findAll();
    }

    // ✅ TIMETABLE APIs

    @GetMapping("/timetable/{year}")
    public List<Timetable> getTimetable(@PathVariable String year) {
        return timeRepo.findByYear(year);
    }

    @GetMapping("/timetables")
    public List<Timetable> getAllTimetables() {
        return timeRepo.findAll();
    }

    @PostMapping("/timetable")
    public String addTimetable(@RequestBody Timetable timetable) {
        timeRepo.save(timetable);
        return "Class added successfully!";
    }

    @DeleteMapping("/timetable/{id}")
    public String deleteTimetable(@PathVariable Long id) {
        timeRepo.deleteById(id);
        return "Class deleted successfully!";
    }

    // ✅ DEREGISTER STUDENT
    @DeleteMapping("/student/{id}")
    public String deregister(@PathVariable Long id) {
        repo.deleteById(id);
        return "Student deregistered successfully!";
    }

    // ✅ SERVER NETWORK INFO & SSID DETECTION
    @GetMapping("/server-network")
    public Map<String, String> getServerNetwork() {
        Map<String, String> map = new HashMap<>();
        map.put("ssid", getActiveSsid());
        map.put("ip", getServerIp());
        return map;
    }

    private String getServerIp() {
        try {
            Enumeration<NetworkInterface> interfaces = NetworkInterface.getNetworkInterfaces();
            while (interfaces.hasMoreElements()) {
                NetworkInterface iface = interfaces.nextElement();
                if (iface.isLoopback() || !iface.isUp() || iface.isVirtual())
                    continue;

                Enumeration<InetAddress> addresses = iface.getInetAddresses();
                while (addresses.hasMoreElements()) {
                    InetAddress addr = addresses.nextElement();
                    if (addr.getHostAddress().contains(".")) {
                        return addr.getHostAddress();
                    }
                }
            }
        } catch (Exception e) {
            System.err.println("Error reading server IP: " + e.getMessage());
        }
        return "127.0.0.1";
    }

    private String getActiveSsid() {
        try {
            ProcessBuilder pb = new ProcessBuilder("netsh", "wlan", "show", "interfaces");
            Process p = pb.start();
            BufferedReader reader = new BufferedReader(new InputStreamReader(p.getInputStream()));
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.trim().startsWith("SSID")) {
                    String[] parts = line.split(":", 2);
                    if (parts.length > 1) {
                        return parts[1].trim();
                    }
                }
            }
        } catch (Exception e) {
            System.err.println("Error reading SSID: " + e.getMessage());
        }
        return "Disconnected/Wired";
    }

    private boolean isSameSubnet(String ip1, String ip2) {
        if (ip1 == null || ip2 == null) return false;
        
        // Normalize IPv6 loopback to IPv4 loopback
        if (ip1.equals("0:0:0:0:0:0:0:1") || ip1.equals("127.0.0.1")) ip1 = "127.0.0.1";
        if (ip2.equals("0:0:0:0:0:0:0:1") || ip2.equals("127.0.0.1")) ip2 = "127.0.0.1";
        
        if (ip1.equals("127.0.0.1") || ip2.equals("127.0.0.1")) return true;
        
        String[] parts1 = ip1.split("\\.");
        String[] parts2 = ip2.split("\\.");
        if (parts1.length >= 3 && parts2.length >= 3) {
            return parts1[0].equals(parts2[0]) && 
                   parts1[1].equals(parts2[1]) && 
                   parts1[2].equals(parts2[2]);
        }
        return false;
    }
}