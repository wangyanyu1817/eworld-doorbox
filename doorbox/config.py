
config = {
    'device': 'recver',
    'sender': {
        'address': 1,
        'type': 1, # 1:有线 2:无线
        'feq': 1,  # 数据发送频率 unit: 5ms
        'timeout': 500,
    },
    'recver': {
        'address': 1,
        'type': 1, # 1为无线端为发送器，有线端为AGV ,2 相反
        'feq': 1,  # 数据发送频率 unit: 5ms
        # 接收器改为透传，取消超时设置2021年12月27日 11点13分
        'timeout': 500, #接收器与发送器断开时间 unit: 5ms       
    },
    'callbox': {
        'feq': 20,  # 数据发送频率 unit: 5ms
    }

}
class key_stat:
    enable = 0
    disable = 1
class led_stat:
    dark = 0
    enable = 1 # 1 是高电平 0是低电平
    disable = 0
    light = 1
    twink = 2
    fast_twink = 3
    unknown = 4
button_cnt = 4
datapool = {
    'pulse_enable':0,
    'address':0,
    # 'key_cnt': [0] * button_cnt, # 长短按
    # 'last_key': [0] * button_cnt, # 翻转按
    'key': [0] * button_cnt,
    'led': [0] * button_cnt,
    # 'last_state': [led_stat.dark] * button_cnt,
    'state': [led_stat.dark] * button_cnt,
    # 'fast_twink_cnt': 0,
    # 'fast_twink_max': 5,
}

remoter_datapool = {
    'run': 1,
    'reset': 1,
    'straight': 1,
    'shift': 1,
    'spin': 1,
    'estop': 0, # agv 急停状态
    'patrol': 1,
    'lighting': 1,
    'jacking-man-auto': 1, 
    'up': 1,
    'down': 1, # 
    'back1': 1,
    'back2': 1,
    'back3': 1,
    'back4': 1,
    'lowPower': 0, # 电量灯，常亮，低电量闪
    'commstat': 0, 
    'batte': 0, #
    'speed': 0, # 速度输出
    'inspeed': 0, # 车体实际速度 0~50 m/min
    'inpower': 0, # 车体实际电量 0~100
    'agvstat': 0, # 车体实际状态
    'agvmode': 0, # 车体实际运行模式
    'angle': 0, # 角度输出
    'redstop': 1,
    'status': 0,
    'wireless_lost':0, # 发射器无线丢失
    'wire_enable': 1,
    'rock_idle' : 1, # 摇杆全部释放时为1，
    'keepalive': 0, # 接收板无线通道保活，无线接收不到数据记数。超 600 后，发送默认信息然后清零
    'remotestat':1, # 屏幕上显示的遥控器状态，0 启动， 1 握手，2 通信
# 
}