package com.example.demo.model;

import jakarta.persistence.*;

@Entity
public class Student {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String mac;
    private String name;
    private String email;
    private String sapId;
    private String year;
    private String subject;
    private String status;
    private String timestamp;

    // getters and setters

    public Long getId() { return id; }

    public String getMac() { return mac; }
    public void setMac(String mac) { this.mac = mac; }

    public String getName() { return name; }
    public void setName(String name) { this.name = name; }

    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }

    public String getSapId() { return sapId; }
    public void setSapId(String sapId) { this.sapId = sapId; }

    public String getYear() { return year; }
    public void setYear(String year) { this.year = year; }

    public String getSubject() { return subject; }
    public void setSubject(String subject) { this.subject = subject; }

    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }

    public String getTimestamp() { return timestamp; }
    public void setTimestamp(String timestamp) { this.timestamp = timestamp; }
}