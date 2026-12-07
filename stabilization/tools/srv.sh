#!/bin/bash
curl -s -o /dev/null localhost:8765 || (cd C:/Users/USER/Desktop/PCS/h && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &)
curl -s -o /dev/null localhost:8766 || (cd C:/Users/USER/Desktop/PCS/tools && setsid nohup python3 mocksb.py >/dev/null 2>&1 &)
sleep 1.5
