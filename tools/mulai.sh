#!/bin/bash
pkill -f "streamlit run" ; sleep 1
cd /home/claude/SATRIA_Dashboard && nohup streamlit run app.py --server.port 8599 --server.headless true --server.runOnSave false > /tmp/st.log 2>&1 &
sleep 5
