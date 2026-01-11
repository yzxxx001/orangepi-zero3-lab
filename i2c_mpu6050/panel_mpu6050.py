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

print("按 Ctrl+C 停止")

def draw_bar(val, scale=10):
    # 动态调整条形图长度
    # 加速度 scale=10 (1g = 10个#)
    # 陀螺仪 scale=0.1 (100度/s = 10个#)
    length = int(val * scale)
    if length > 20: length = 20 # 限制最大长度防止换行
    if length < -20: length = -20
    
    if length > 0:
        return "+" + "#" * length
    else:
        return "-" + "#" * abs(length)

try:
    while True:
        # 读取并转换
        ax = read_raw_data(ACCEL_XOUT_H) / 16384.0
        ay = read_raw_data(ACCEL_YOUT_H) / 16384.0
        az = read_raw_data(ACCEL_ZOUT_H) / 16384.0
        
        gx = read_raw_data(GYRO_XOUT_H) / 131.0
        gy = read_raw_data(GYRO_YOUT_H) / 131.0
        gz = read_raw_data(GYRO_ZOUT_H) / 131.0
        
        # 格式化输出
        # \033[2J\033[H 是清屏并光标归位指令，比 clear 命令更快
        print(f"\033[2J\033[H", end="") 
        print(f"=== MPU6050 6-Axis Data ===")
        print(f"---------------------------")
        print(f"[ACCEL] (g)")
        print(f"  X: {ax:6.2f} {draw_bar(ax, 10)}")
        print(f"  Y: {ay:6.2f} {draw_bar(ay, 10)}")
        print(f"  Z: {az:6.2f} {draw_bar(az, 10)}")
        print(f"---------------------------")
        print(f"[GYRO] (deg/s)")
        print(f"  X: {gx:6.1f} {draw_bar(gx, 0.1)}")
        print(f"  Y: {gy:6.1f} {draw_bar(gy, 0.1)}")
        print(f"  Z: {gz:6.1f} {draw_bar(gz, 0.1)}")
        
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\n停止")
