# 🌐 Quick Guide: Share Your App with Anyone on the Internet

## ⚡ Using ngrok (5 minutes)

### **What is ngrok?**
ngrok creates a secure public URL that tunnels to your local app. Anyone with the link can access your app from anywhere in the world!

---

## 🚀 Setup Steps

### **Step 1: Download ngrok**

1. **Go to**: https://ngrok.com/download
2. **Click**: "Download for Windows"
3. **Extract** the `ngrok.exe` file
4. **Move** `ngrok.exe` to your project folder:
   ```
   c:\Users\ksdt2\OneDrive\Desktop\New folder\GPS_Project\
   ```

---

### **Step 2: Sign Up (FREE)**

1. **Go to**: https://dashboard.ngrok.com/signup
2. **Sign up** with your email (completely free)
3. **Go to**: https://dashboard.ngrok.com/get-started/your-authtoken
4. **Copy** your authtoken (looks like: `2abc123def456...`)

---

### **Step 3: Configure ngrok**

Open PowerShell in your GPS_Project folder and run:

```powershell
.\ngrok.exe config add-authtoken YOUR_TOKEN_HERE
```

Replace `YOUR_TOKEN_HERE` with the token you copied.

---

### **Step 4: Start Sharing!**

**Option A - Use the batch file (Easiest):**
```
Double-click: share_app_online.bat
```

**Option B - Manual commands:**

1. **Start Streamlit** (in one terminal):
   ```powershell
   streamlit run app.py
   ```

2. **Start ngrok** (in another terminal):
   ```powershell
   .\ngrok.exe http 8501
   ```

---

## 🎯 Get Your Shareable Link

After running ngrok, you'll see something like:

```
Session Status                online
Forwarding                    https://abcd-1234-5678.ngrok-free.app -> http://localhost:8501
```

**Your public link is**: `https://abcd-1234-5678.ngrok-free.app`

---

## 📤 Share This Link!

Copy and share your ngrok link with:
- ✅ Your professor
- ✅ Classmates anywhere in the world
- ✅ Project partners
- ✅ Anyone with internet access

**They can access your app instantly!**

---

## 💡 Important Notes

### **While ngrok is running:**
- ✅ Anyone with the link can access your app
- ✅ Works from anywhere in the world
- ✅ Secure HTTPS connection
- ✅ No router configuration needed

### **Limitations (Free tier):**
- ⏰ Link expires after 2 hours of inactivity
- 🔄 New link each time you restart ngrok
- 👥 Limited concurrent users (40/minute)

### **To keep sharing:**
- Keep your computer on
- Keep Streamlit running
- Keep ngrok running

---

## 🎓 For Your Class Presentation

**Share the link in:**
- Zoom/Teams chat
- Email to professor
- WhatsApp/Discord
- Canvas discussion
- Project report

**Example message:**
```
🛰️ GPS Multipath Mitigation Demo

Try our live simulation:
https://your-ngrok-link.ngrok-free.app

Experiment with different mitigation strategies!

- Anusuri Bhuvan Sai & Bandaru Hema Mounika
ESE 525 - Fall 2025
```

---

## 🔧 Troubleshooting

**Q: "ngrok is not recognized"**
- Make sure `ngrok.exe` is in your GPS_Project folder
- Run: `.\ngrok.exe` (with the dot-slash)

**Q: "Invalid authtoken"**
- Get a new token from: https://dashboard.ngrok.com/get-started/your-authtoken
- Run the config command again

**Q: "Failed to start tunnel"**
- Make sure Streamlit is running first
- Check if port 8501 is in use

**Q: Link not working**
- Restart both Streamlit and ngrok
- Check your internet connection

---

## 🌟 Alternative: Permanent Hosting

If you want a **permanent link** that works forever:

### **Use Streamlit Community Cloud (FREE)**

1. Upload code to GitHub (create account at github.com)
2. Go to https://share.streamlit.io
3. Deploy your app
4. Get permanent link: `https://your-name-gps-app.streamlit.app`

See `DEPLOYMENT.md` for detailed instructions.

---

## 📊 Comparison

| Feature | ngrok | Streamlit Cloud |
|---------|-------|-----------------|
| Setup Time | 5 minutes | 10 minutes |
| Duration | Active session | **Permanent** |
| Link Type | Changes each time | **Fixed forever** |
| Best For | Quick demos | Final submission |

---

## ✅ Quick Checklist

- [ ] Download ngrok.exe
- [ ] Sign up for ngrok account
- [ ] Get authtoken
- [ ] Configure ngrok
- [ ] Start Streamlit
- [ ] Start ngrok
- [ ] Copy public URL
- [ ] Share with others!

---

**Need help?** 
- ngrok docs: https://ngrok.com/docs
- ngrok support: https://ngrok.com/docs/getting-started

**Ready to share!** 🚀
