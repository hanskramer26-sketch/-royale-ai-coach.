# Vision & Connect
## Vision
Install dependencies in the existing virtual environment:
```powershell
.\.venv\Scripts\python.exe -m pip install ultralytics opencv-python
.\.venv\Scripts\python.exe vision.py recording.mp4 --weights royale_custom.pt
```
A custom detector checkpoint trained on labeled game screenshots is required; it is not included. Generic YOLO weights do not recognize Clash Royale cards. Output is annotated JPEGs and JSONL detections with confidence and normalized bounding boxes. No automatic tactical interpretation or real-time capture yet.
## PC Connect
On Windows run ipconfig to find the PC's private IPv4 address. Bind to that address:
```powershell
.\.venv\Scripts\python.exe connect.py --host YOUR_PRIVATE_IPV4
```
On iPhone in Safari open http://YOUR_PRIVATE_IPV4:8765 and enter the random code printed on the PC. Both devices must be on the same trusted private network; permit the port only on the private Windows firewall profile if necessary. Do not expose this server to the internet or use public Wi-Fi: HTTP is not encrypted. This is a separate local dashboard, not yet integrated with the HTTPS GitHub Pages PWA. It reports GPU, checkpoint availability and simulator card count. It does not remotely start training or control the game.
