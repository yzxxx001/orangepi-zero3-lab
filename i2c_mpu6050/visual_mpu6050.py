import smbus
import time
import plotext as plt

# --- MPU6050 寄存器 ---
PWR_MGMT_1   = 0x6B
SMPLRT_DIV   = 0x19
CONFIG       = 0x1A
GYRO_CONFIG  = 0x1B
INT_ENABLE   = 0x38
ACCEL_XOUT_H = 0x3B
ACCEL_YOUT_H = 0x3D
ACCEL_ZOUT_H = 0x3F
GYRO_XOUT_H  = 0x43
GYRO_YOUT_H  = 0x45
GYRO_ZOUT_H  = 0x47

bus = smbus.SMBus(3)
Device_Address = 0x68

def MPU_Init():
    bus.write_byte_data(Device_Address, SMPLRT_DIV, 7)
    bus.write_byte_data(Device_Address, PWR_MGMT_1, 1)
    bus.write_byte_data(Device_Address, CONFIG, 0)
    bus.write_byte_data(Device_Address, GYRO_CONFIG, 24)
    bus.write_byte_data(Device_Address, INT_ENABLE, 1)

def read_raw_data(addr):
    high = bus.read_byte_data(Device_Address, addr)
    low = bus.read_byte_data(Device_Address, addr+1)
    value = ((high << 8) | low)
    if(value > 32768):
        value = value - 65536
    return value

MPU_Init()

# --- 数据缓存 (6条线) ---
data = {
    'ax': [], 'ay': [], 'az': [],
    'gx': [], 'gy': [], 'gz': []
}
max_points = 50 

try:
    while True:
        # 1. 读取加速度 (g)
        ax = read_raw_data(ACCEL_XOUT_H) / 16384.0
        ay = read_raw_data(ACCEL_YOUT_H) / 16384.0
        az = read_raw_data(ACCEL_ZOUT_H) / 16384.0
        
        # 2. 读取陀螺仪 (deg/s)
        gx = read_raw_data(GYRO_XOUT_H) / 131.0
        gy = read_raw_data(GYRO_YOUT_H) / 131.0
        gz = read_raw_data(GYRO_ZOUT_H) / 131.0
        
        # 3. 更新列表
        for key, val in zip(['ax','ay','az','gx','gy','gz'], [ax,ay,az,gx,gy,gz]):
            data[key].append(val)
            if len(data[key]) > max_points:
                data[key].pop(0)

        # --- 绘图逻辑 ---
        plt.clt()  # 清屏
        plt.cld()  # 清数据
        
        # 定义双子图：2行1列
        plt.subplots(2, 1)
        
        # 第1张图：加速度计
        plt.subplot(1, 1)
        plt.plot(data['ax'], label="Ax", color="red")
        plt.plot(data['ay'], label="Ay", color="green")
        plt.plot(data['az'], label="Az", color="blue")
        plt.ylim(-2, 2)
        plt.title("Accelerometer (g)")
        
        # 第2张图：陀螺仪
        plt.subplot(2, 1)
        plt.plot(data['gx'], label="Gx", color="red")
        plt.plot(data['gy'], label="Gy", color="green")
        plt.plot(data['gz'], label="Gz", color="blue")
        # plt.ylim(-250, 250) # 假设范围，你可以甩动板子看看是否需要调整
        plt.title("Gyroscope (deg/s)")
        
        plt.show()
        time.sleep(0.05) # 加快刷新率

except KeyboardInterrupt:
    plt.clt()
    print("已停止")
