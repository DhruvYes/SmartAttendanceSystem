package com.example.demo.model;

import jakarta.persistence.*;

@Entity
public class Timetable {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String year;       // e.g., "1st Year", "2nd Year"
    private String dayOfWeek;  // e.g., "Monday", "Tuesday"
    private String subject;
    private String startTime;  // e.g., "10:00 AM"
    private String endTime;    // e.g., "11:00 AM"

    public Long getId() { return id; }
    
    public String getYear() { return year; }
    public void setYear(String year) { this.year = year; }

    public String getDayOfWeek() { return dayOfWeek; }
    public void setDayOfWeek(String dayOfWeek) { this.dayOfWeek = dayOfWeek; }

    public String getSubject() { return subject; }
    public void setSubject(String subject) { this.subject = subject; }

    public String getStartTime() { return startTime; }
    public void setStartTime(String startTime) { this.startTime = startTime; }

    public String getEndTime() { return endTime; }
    public void setEndTime(String endTime) { this.endTime = endTime; }
}
