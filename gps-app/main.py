import os
import time
import serial
import pynmea2 as nmea
import threading
from flask import Flask, jsonify

ser = serial.Serial("/dev/cu.usbmodem11301", 9600, timeout=1)
latest = {"fix": False, "lat": None, "lon": None,
          "alt": None, "sats": 0, "hdop": None}

# last known position, saved next to this file as "lat,lon,alt"
lastFile = os.path.join(os.path.dirname(os.path.abspath(__file__)), "last_known.txt")
lastSave = 0

def loadLast():
    try:
        lat, lon, alt = open(lastFile).read().strip().split(",")
        latest["lat"] = float(lat)
        latest["lon"] = float(lon)
        latest["alt"] = float(alt) if alt != "" else None
    except (FileNotFoundError, ValueError):
        pass

def saveLast():
    alt = "" if latest["alt"] is None else latest["alt"]
    tmp = lastFile + ".tmp"
    with open(tmp, "w") as f:
        f.write(f"{latest['lat']},{latest['lon']},{alt}")
    os.replace(tmp, lastFile)   # swap in one step so a power cut can't leave half a file

def findDD(NMEA_Format, direction):
    mult =1
    if(direction == "S"):
        mult =-1
    elif(direction == "W"):
        mult = -1
    dot =NMEA_Format.find(".")
    degrees =NMEA_Format[:dot -2]
    minutes =NMEA_Format[dot - 2:]
    return round((mult * (int(degrees) + (float(minutes)/60))), 5)

def gps_reader():
    global lastSave
    while True:
        line =ser.readline().decode("ascii", errors ="ignore").strip()
        try:
            msg =nmea.parse(line)
        except nmea.ParseError:
            continue
        if isinstance(msg, nmea.GGA):
            latest["sats"] = int(msg.num_sats or 0)
            if not msg.gps_qual:
                latest["fix"] =False
            else:
                latest["fix"] =True
                latest["lat"] =findDD(msg.lat, msg.lat_dir)
                latest["lon"] =findDD(msg.lon, msg.lon_dir)
                latest["alt"] =msg.altitude
                latest["hdop"] =float(msg.horizontal_dil)
                if time.time() - lastSave > 10:   # every 10 s, easy on an SD card
                    saveLast()
                    lastSave =time.time()

app = Flask(__name__)

@app.route("/api/gps")
def api_gps():
    return jsonify(latest)

@app.route("/")
def index():
    return app.send_static_file("index.html")

if __name__ == "__main__":
    loadLast()
    threading.Thread(target=gps_reader, daemon =True).start()
    app.run(port =5000)