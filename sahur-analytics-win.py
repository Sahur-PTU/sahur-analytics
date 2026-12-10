# sahur-system-[2] / v-1.2 / 25.11.2026 - analytics / anatoly and caktuz

from os import system as os_system, path as os_path
from sys import platform as sys_platform
from subprocess import check_output as sbprc_check_output
from shutil import disk_usage as shutil_disk_usage
from pathlib import Path
import socket
import tkinter
import threading

import psutil
import requests
from icmplib import ping

import time
import datetime


version = "v 1.2 / 25.11.2026"
#os_system('mode con: cols=45 lines=6')

if sys_platform == "win32": clearOutput = 'cls'
else: clearOutput = 'clear'


time_now = "none"
ping_now = "none"
public_ip = "none"
local_ip = "none"
datetime_now = "none"
currencies = {'eur':'none', 'usd':'none', 'cny':'none'}
weather = "none"
city = "none"
disk_data = {'vsego':'none','zanyato':'none','svobodno':'none'}
disk_name = "/"
disks_list = []
disks_names_list = []
disks_count = 0


def time_info():
  try:
    global time_now
    time_now = str(datetime.datetime.now())[:-7]
  except: time_now = "       ERROR       "; return False
  else: return True

def ping_info():
  try:
   # privileged=False позволяет запускать без прав root/администратора
    response = ping("8.8.8.8", count=2, interval=0.2, timeout=3, privileged=False) # ICMP-запросы
    
    if response.is_alive:
       response = str(response.avg_rtt)[:5]
    else: response = "ERROR"

    if len(response) < 5: # форматирование 
        if len(response) < 2: 
            response = '0'+ response
        if '.' not in response:
            response = response + '.' + ("0" * (5 - len(response)))
        else: response = response + ("0" * (5 - len(response)))

    global ping_now; ping_now = response[:5]

  except: ping_now = 'ERROR'; return False
  else: return True

def ip_addresses():
  try:
    global public_ip, local_ip
    try: # белый айпи
      public_ip = requests.get('https://ifconfig.me', timeout=5).text.strip()
    except requests.RequestException as e: public_ip = f"Ошибка при получении белого IP: {e}"
    try: # серый айпи
      hostname = socket.gethostname()
      local_ip = socket.gethostbyname(hostname)
    except: local_ip = 'Ошибка при получении локального IP'

    public_ip = '173.92.217.22'
    if len(local_ip) < 15: # форматирование 
        local_ip = local_ip + (" " * (15 - len(local_ip)))
    if len(public_ip) < 15: 
        public_ip = public_ip + (" " * (15 - len(public_ip)))

    local_ip = local_ip[:15]
    public_ip = public_ip[:15]
  except: 
    public_ip = 'RROR ERROR ERRO'
    return False
  else: return True
  

def weather_info():
  try:
    global weather, public_ip, city
 
    # Определение координат по IP через ipwho.is (работает по HTTPS без ключа)
    req_ip_crd = requests.get(f"https://ipinfo.io/{public_ip.strip()}/json", timeout=5) # запрашиваем геоданные
    geo_data = req_ip_crd.json()

    x, y = geo_data['loc'].split(",")
    city = geo_data.get("city")[:10]

    # запрос по полученным координатам
    weather_url = (
      f"https://api.open-meteo.com/v1/forecast?"
      f"latitude={x}&longitude={y}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code"
    )

    req_weather = requests.get(weather_url, timeout=5) # запрашиваем погоду
    weather_data = req_weather.json()

    current = weather_data["current"]
    weather = f"{current['temperature_2m']}°C {current['relative_humidity_2m']}% {str(current["wind_speed_10m"]/3.6)[:3]}м/с"
      
    if len(weather) < 18: # форматирование 
      raznica = 18 - len(weather)
      num_1 = raznica // 2 
      num_2  = raznica - num_1
      weather = (' ' * num_1) + weather + (' ' * num_2)

    weather = weather[:18]

  except requests.RequestException as e:
      weather = "request error     "; 
      return False
      #print(f"[weather] request error : {e} \n")
      #except: weather  = "something error   "
  else: return True


def disk_info():
  try:
    path = '/'
    usage = shutil_disk_usage(path) 
    gb = 2 ** 30 # байты в гигабайты
    disk_data['vsego'] = f"{usage.total / gb:.2f}"[:6]
    disk_data['zanyato'] = f"{usage.used / gb:.2f}"[:6]
    disk_data['svobodno'] = f"{usage.free / gb:.2f}"[:6] 
    
    for el in disk_data: # форматирование
      if len(disk_data[el]) < 6: 
        disk_data[el] = (' ' * (4-len(disk_data[el]))) + disk_data[el]
            
        if '.' not in disk_data[el] and len(disk_data[el]) < 5:
            disk_data[el] =  disk_data[el] + '.' + ('0' * (6-len(disk_data[el])))
        else: 
            disk_data[el] =  ('0' * (6-len(disk_data[el]))) + disk_data[el] 
      disk_data[el] = disk_data[el][:6]


    global disks_list, disks_names_list, disk_name, disks_count

    disks_plenty = []
    partitions = psutil.disk_partitions()
    for p in partitions: 
       if p.fstype == 'NTFS': disks_plenty.append(p.device)
    disks_list = list(disks_plenty) # перезапись шобы не дублировались элементы

    if sys_platform == "win32": # это типа имена накопителей получать 
        cmd = ["powershell","-NoProfile","-Command","Get-PhysicalDisk | Select-Object -ExpandProperty FriendlyName",]
        output = sbprc_check_output(cmd, text=True).strip() 
        disks_names_list = list(set([line.strip() for line in output.splitlines() if line.strip()]))

    if sys_platform.startswith("linux"):
        # lsblk -d выводит только сами устройства (без разделов sda1, sda2 и т.д.)
        cmd = ["lsblk", "-d", "-n", "-o", "NAME,TYPE"]  # -n убирает заголовки, -o NAME,TYPE выводит имя и тип
        output = sbprc_check_output(cmd, text=True).strip()
        disks_list = [line.split()[0] for line in output.splitlines() if line.endswith("disk")] # Фильтрация. только тип 'disk' (отсекает loop-устройства и CD-ROM)

    disks_count = len(disks_list)
    
    current_path = Path(__file__).resolve()
    disk_name = current_path.anchor

    if len(disk_name) < 3:
       disk_name = disk_name + (" " * (3-len(disk_name)))[:3]

  except: disks_count = 0; return False
  else: return True

def currency_rate():
  try:
    url = 'https://www.cbr-xml-daily.ru/daily_json.js'
    response = requests.get(url, timeout=5)
    if response.status_code == 200:
            data = response.json()
        # Поиск курса валюты по её коду (например, USD или EUR)
            currencies['eur'] = str(data['Valute']["EUR"]['Value'])[0:6]
            currencies['usd'] = str(data['Valute']["USD"]['Value'])[0:6]
            currencies['cny'] = str(data['Valute']["CNY"]['Value'])[0:6]
            return True
    else: 
       for valute in currencies: currencies[valute] = 'error'
       return "Ошибка подключения к серверу"
  except: 
     for valute in currencies: currencies[valute] = 'ERROR'
     return False
  else: return True
       



loop = -1
def update_data_on_time():
  try:
    global loop

    while True:
      if loop < 0:
          get_time = time_info()
          get_ping = ping_info()
          get_ip = ip_addresses()
          get_disk = disk_info()
          get_currencies = currency_rate()
          get_weather = weather_info()

      time.sleep(1)
      timeStamp = time.time()
      loop += 1

      get_time = time_info()
      if loop % 2: 
          get_ping = ping_info()
      if loop >= 10: 
          get_disk = disk_info()
      if loop >= 60: 
          loop = 0
          get_weather = weather_info()
          get_currencies = currency_rate()
          get_ip = ip_addresses()
   
      # отладочный лог
      #print(f" loop: {loop} / t: {str(time.time()-timeStamp)[0:5]} | time: {get_time} | ping: {get_ping} | ip: {get_ip} | disk: {get_disk} | currencies: {get_currencies} | weather: {get_weather}")
    
  except IndexError as e: print('indexError', e)
  except KeyboardInterrupt: return 0
  #except: pass   



def window():
  def update_data():
      # обновляем текст в метках
      label_TIME.config(text=time_now)
      label_PING.config(text=f" ping : {ping_now} ms ")
      label_LOCAL_IP.config(text="L IP: "+local_ip)
      label_PUBLIC_IP.config(text="P IP: "+public_ip)

      label_EUR.config(text=f"EUR : {currencies['eur']}")
      label_USD.config(text=f"USD : {currencies['usd']}")
      label_CNY.config(text=f"CNY : {currencies['cny']}")

      label_TEKUSHIY.config(text=f" Текущий: {disk_name} ")
      label_SVO.config(text=f" Свободно: {disk_data['svobodno']} из {disk_data['vsego']} GB")
      tab_CITY.config(text=' '+city)
      label_WEATHER.config(text=weather)

      # Планируем следующий вызов этой же функции через 800 мс
      root.after(1000, update_data)

  
  def write(): # бурда просто типа писать в файл и читать из него
    with open('output.txt', 'w') as file:
       file.write(entry_TEXT.get())
  def read():
    try:
      with open('output.txt', 'r') as file:
        r = tkinter.Label(root, text=file.read())
        r.place(x=10,y=120)
    except FileNotFoundError: print("файл не найден")

  root = tkinter.Tk() # создание окна
  root.title("Sahur Analytics")
  root.iconbitmap(r"sahur-logo.ico")
  root.geometry("350x200")
  root.wm_attributes('-alpha', 0.9)
  root.configure(bg="#584e4e") # или root['bg'] = 'blue'

  root.after(1000, update_data) # обновление данных

  label_TIME = tkinter.Label(root, text=time_now,width=18, height=1, font=("Arial", 9)) # ----------------- Время
  label_TIME.place(x=210, y=10)

  label_PING = tkinter.Label(root, text=f" ping : {ping_now} ms ") # -------------------------------------- Пинг
  label_PING.place(x=250, y=95)

  
  label_LOCAL_IP = tkinter.Label(root, text="L IP: "+local_ip, width=16) # -------------------------------- Айпишки
  label_LOCAL_IP.place(x=223, y=40)
  label_PUBLIC_IP = tkinter.Label(root, text="P IP: "+public_ip, width=16)
  label_PUBLIC_IP.place(x=223, y=65)

  label_EUR = tkinter.Label(root,text=f"EUR : {currencies['eur']}", width=12, height=1,font=("Arial", 9)) # Валюты
  label_EUR.place(x=250, y=125)
  label_USD = tkinter.Label(root,text=f"USD : {currencies['usd']}", width=12, height=1,font=("Arial", 9))
  label_USD.place(x=250, y=148)
  label_CNY = tkinter.Label(root,text=f"CNY : {currencies['cny']}", width=12, height=1,font=("Arial", 9))
  label_CNY.place(x=250, y=171)

  tab_DISKS_COUNT = tkinter.Label(root, text=f" Дисков: {disks_count} шт", width=12,)# bg="#4EAD13",fg="#EBE9D5") # --- Диски
  tab_DISKS_COUNT.place(x=63, y=146)
  label_TEKUSHIY = tkinter.Label(root, text=f" Текущий: {disk_name} ", width=11, )# bg="#0DB656",fg="#EBE9D5")
  label_TEKUSHIY.place(x=161, y=146)
  label_SVO = tkinter.Label(root, text=f" Свободно: {disk_data['svobodno']} из {disk_data['vsego']} GB", width=25, )#bg="#359C0F",fg="#EBE9D5")
  label_SVO.place(x=63, y=171)

  tab_WEATHER = tkinter.Label(root, text="Погода", width=7, font=("Arial", 10),) #bg="#27A4A0",fg="#EBE9D5") # ------- Погода
  tab_WEATHER.place(x=80, y=40)
  tab_CITY  = tkinter.Label(root, text=' '+city, width=8, font=("Arial", 10), )#bg="#1A918D",fg="#EBE9D5")
  tab_CITY.place(x=144, y=40)
  label_WEATHER = tkinter.Label(root, text=weather, width=16, font=("Arial", 10), )#bg="#26837F",fg="#EBE9D5")
  label_WEATHER.place(x=80, y=64)


  btn_EXIT = tkinter.Button(root, text='Выйти', command=root.destroy, width=6)
  btn_EXIT.place(x=10, y=10)
  btn_READ = tkinter.Button(root, text='Чтение', command=read, width=6)
  btn_READ.place(x=10, y=40)

  entry_TEXT = tkinter.Entry(root, width=6)
  entry_TEXT.place(x=10, y=145)
  button_WRITE = tkinter.Button(root, text="запись", command=write, width=5, height=1)
  button_WRITE.place(x=10, y=165)

  root.mainloop()



def settings(): # потом доделаю
  print("""
enter : «disk <name>» to change disk
        «none»""")
  set_data = input('>> ') 
   
  if set_data.startswith('disk '):
    if set_data[-1:] in ('C','c','D','d','E','e','F','f'):
        global disk_name
        disk_name = set_data[-1:]+':/'
        print('disk',disk_name)
        print('saved')
   


def main() :
  #while True:
    time.sleep(0.5)
    try: 
        #settings()
        
        t2 = threading.Thread(target=update_data_on_time, daemon=True, name="update_data") # пока пусть будет
        t2.start()

        _window = window()

        t2.join()

    except KeyboardInterrupt: return 1

_main = main()