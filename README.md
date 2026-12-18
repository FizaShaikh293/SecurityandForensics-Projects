# 🔐 Cybersecurity & Digital Forensics Projects

Welcome to my cybersecurity portfolio.

This repository brings together projects I've worked on across cybersecurity, digital forensics, SOC monitoring, web security, blockchain and machine learning.

Most of these projects started as hands-on experiments or university work and grew into something I could actually use to build and test my skills.

## 🚨 Featured Projects

### 🕵️ Log Detective | SOC Investigation Game

Turn security logs into a game.

Log Detective is a browser-based SOC investigation game where players analyse security events, identify suspicious behaviour, classify threats, avoid false positives and progress through SOC analyst ranks.

The game includes scenarios involving:

- 🔨 Brute-force attacks
- 🎣 Phishing
- ⚡ Suspicious PowerShell activity
- 👤 Rogue administrator accounts
- 🦠 Ransomware indicators
- 👨‍💻 Legitimate user behaviour

**Tech Stack:**
React JavaScript Vite Framer Motion Lucide React HTML CSS JSON Vercel

🎮 Play Log Detective

💻 View Project

SIEM logs, but with XP and dramatic neon lighting. 💚

---

### 🛡️ SOC Monitoring Lab

A hands-on virtual SOC environment built to practise endpoint monitoring, security event analysis, threat hunting and investigation.

The lab uses Wazuh, Windows 11, Sysmon, Kali Linux and VirtualBox.

During the project I:

- Set up a virtualised SOC environment
- Configured a Windows endpoint for monitoring
- Integrated Windows telemetry with Wazuh
- Monitored and investigated security events
- Used Wazuh Threat Hunting
- Investigated Windows security events, including Event ID 5157
- Reviewed endpoint and command-line activity

**Tech Stack:**
Wazuh Windows 11 Sysmon Kali Linux VirtualBox Windows Event Logs

🔍 View SOC Monitoring Lab

---

### 🎣 Automated Phishing Analysis Tool

A Python-based command-line tool designed to automate phishing email investigation and support SOC triage workflows.

The tool analyses email headers and message content, extracts suspicious URLs, checks email authentication results and gathers external threat intelligence to support phishing investigations.

Key features:

- Email header and body parsing
- SPF, DKIM and DMARC authentication analysis
- URL and domain extraction
- WHOIS domain information lookup
- VirusTotal URL and domain reputation checks
- Heuristic phishing risk scoring
- Automated JSON and TXT investigation reports
- Offline analysis with optional external intelligence lookups
- Automated unit testing

**Tech Stack:**
Python VirusTotal API WHOIS Requests Rich unittest

💻 [View Automated Phishing Analysis Tool](./Automated-Phishing-Analysis)

---

### 🌐 Directory Traversal Attack Simulation

A hands-on web application security project exploring how improper input validation can lead to directory traversal vulnerabilities.

The project demonstrates how manipulated file paths can be used to access files outside an application's intended directory and explores defensive approaches to the vulnerability.

💻 View Project

---

### ⛓️ Privacy-Preserving Monero Forensics

A research and development project exploring how machine learning can be used to analyse Monero transaction behaviour while considering privacy.

The project combines blockchain analysis, behavioural feature engineering, machine learning and privacy-preserving techniques.

**Focus Areas:**

- Monero transaction behaviour
- Machine learning
- Blockchain forensics
- Anomaly detection
- Privacy-preserving analysis

💻 View Project

---

## 🧪 What I Like Building

I'm particularly interested in projects where I can go beyond reading about a security concept and actually build something, break something, investigate it, and understand why it happened.

Some of the areas I've explored include:

- 🛡️ SOC & Security Operations
- 🔎 Digital Forensics
- 🕵️ Threat Hunting
- 🌐 Web Application Security
- ⛓️ Blockchain Security & Forensics
- 🤖 Machine Learning for Cybersecurity
- 🔐 Cryptography
- 🧪 Security Testing

## 🛠️ Technologies

Python Wazuh Sysmon Kali Linux Windows Burp Suite Wireshark Nmap Git Linux TensorFlow scikit-learn Streamlit VirusTotal API

## 📂 Repository Structure

Each project has its own folder containing its documentation, source code, evidence or supporting material where applicable.

```text
SecurityandForensics-Projects/
│
├── Automated-Phishing-Analysis/
├── Directory-Traversal-BurpSuite/
├── Log-Detective/
├── Privacy-Preserving-Monero-Forensics/
├── soc-monitoring-lab/
└── README.md
```

