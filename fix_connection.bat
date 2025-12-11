@echo off
echo Adding Firewall Rule for Port 8000...
netsh advfirewall firewall add rule name="DeLasGargolas Chat" dir=in action=allow protocol=TCP localport=8000
echo.
echo Firewall Rule Added.
echo.
echo Your IP Addresses:
ipconfig | findstr "IPv4"
echo.
pause
