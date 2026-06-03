# SosialTrace — Full‑Spectrum OSINT Engine

<p align="center">
  <img src="https://raw.githubusercontent.com/thisnull7/sosialtrace/refs/heads/main/so.png" alt="SosialTrace Preview" width="600"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-7.0-red?style=for-the-badge" />
  <img src="https://img.shields.io/badge/python-3.8+-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" />
  <img src="https://img.shields.io/github/stars/thisnull7/sosialtrace?style=for-the-badge" />
</p>

<p align="center">
  <b>Trace anyone, anywhere. Username, email, phone, face, IP, domain — one terminal, no mercy.</b>
</p>

---

## 🔥 What is SosialTrace?

SosialTrace is an all‑in‑one OSINT (Open Source Intelligence) tool that hunts a person's digital footprint across **150+ social media platforms**, email databases, phone carriers, IP geolocation, and more. Built for investigators, security researchers, and those who need to know the truth — fast and furious.

> "The shadows don't hide you anymore. We trace them all."  
> — null7

---

## ⚡ Features

- **Username Sweep** – 150+ social networks checked in seconds (Instagram, Facebook, Twitter, GitHub, TikTok, Snapchat, OnlyFans …)
- **Info‑Stealer Lookup** – Cross‑references with Hudson Rock’s global stealer database (compromised credentials, IPs, system info)
- **Email Forensics** – Gravatar, email prefix cross‑search, disposable email detection
- **Phone Intel** – Country, carrier, timezone, validity (via `phonenumbers`), manual prefix fallback for Indonesia
- **Reverse Image Search** – Generates ready‑to‑use links for Google Lens, Yandex, TinEye, Bing
- **Name Search** – Google dorks + DuckDuckGo snippet scraping
- **IP Lookup** – ISP, geolocation, AS number
- **Domain WHOIS** – Registrar, creation/expiry dates, DNS info
- **Profile Picture Downloader** – Grab images directly from a URL
- **Full Dossier** – Run all intel modules at once
- **Auto‑return Home** – After each task, the tool loops back to the main menu until you exit

---

## 🖥️ Preview

Run it once, and you’ll feel the power:

![SosialTrace Running](https://raw.githubusercontent.com/thisnull7/sosialtrace/refs/heads/main/so.png)

---

## 🛠️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/thisnull7/sosialtrace.git
cd sosialtrace
pip install -r requirements.txt
pip install phonenumbers
python main.py
