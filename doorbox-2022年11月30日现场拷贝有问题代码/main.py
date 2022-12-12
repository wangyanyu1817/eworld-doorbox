# try is off
import struct
import json
from config import *
from pyb import UART, Pin, delay, LED
from sn74 import Sn74

# 自动门输入输出有效电平是低电平
key_map = [
    # 数据池索引        标号        描述      实例 状态
    [0,              'Y6',    'key1',      None,  0],
    [1,            'Y7',    'key2',      None,  0],
    [2,         'Y8',    'key3',      None,  0],
    [3,            'Y1',    'key4',      None,  0],
    [4,             'Y2',    'key5',      None,  0],
    [5,            'X17',    'key6',      None,  0],
    [6,           'X6',    'key7',      None,  0],  
    [7,         'X10',   'key8',      None,  0],  
]
led_map = [
    # 数据池索引        标号        描述      实例 状态
    [ 0,              'Y12',    'led1',      None,  0],
    [ 1,            'Y11',    'led2',      None,  0],
    [ 2,         'X12',    'led3',      None,  0],
    [ 3,            'X11',    'led4',      None,  0],
    [ 4,             'X8',    'led5',      None,  0],
    [ 5,            'X7',    'led6',      None,  0],
    [ 6,           'X6',    'led7',      None,  0],  
    [ 7,         'X5',   'led8',      None,  0],
]

# 缺少移位芯片的驱动
sn_key_map = [
    [
        # 标号        描述
        ['Y3',    'data'],
        ['X18',    'load'],
        ['Y4',    'clock'],
    ],
    [
        None  # 实例
    ]
]

comm_map = [
    # [2, 115200, '有线485', None, []],
    [3, 115200, 'WIFI', None, []],
    # [4, 115200, '串口屏幕', None, []],
]

button_cnt = 8 # 实际有几个按键
# KEY 到位信号
def key_init(datapool, key_map):
    for keys in key_map:
        keys[3] = Pin(keys[1], Pin.IN, Pin.PULL_UP) 
    sn_key_map[1] = Sn74(sn_key_map[0][0][0], sn_key_map[0]
                         [1][0], sn_key_map[0][2][0])
    s = sn_key_map[1].read()
    datapool['address'] = s & 0x7F
    print('address is ', datapool['address'])
    # 信号输出模式由拨码最高位判断，True是脉冲输出信号， False是连续输出信号
    if s & 0x80:
        datapool['pulse_enable'] = True
        print("signal mode: pulse")
    else:
        datapool['pulse_enable'] = False
        print("signal mode: continue")

def enable(a):
    a.high()
def disable(a):
    a.low()
def is_enable(a):
    return a.value() == 1    
# 到位信号采集
def key_handle(datapool, key_map):
    '''key fresh to datapool'''
    i = 0
    for keys in key_map:
        datapool['last_key'][keys[0]] = datapool['key'][keys[0]]
        datapool['key'][keys[0]] = keys[3].value() if i < button_cnt else 0

        #到位信号使能，输出信号复位
        if datapool['key'][keys[0]] and not led_map[i][3].value():
            # led_map[i][3].high()
            disable(led_map[i][3])
        i += 1

# LED 控制信号
def led_init(led_map):
    for leds in led_map:
        leds[3] = Pin(leds[1], Pin.OUT_PP)
        # leds[3].high()
        disable(leds[3])

# def led_handle(datapool, led_map):
#     for leds in led_map:
#         if datapool['state'][leds[0]] == led_stat.light:
#             leds[3].high()
#         elif datapool['state'][leds[0]] == led_stat.dark:
#             leds[3].low()
#         elif datapool['state'][leds[0]] == led_stat.fast_twink:
#             if leds[3].value():
#                 leds[3].low()
#             else:
#                 leds[3].high()
#         elif datapool['state'][leds[0]] == led_stat.twink:
#             if datapool['fast_twink_cnt'] >= datapool['fast_twink_max']:
#                 if leds[3].value():
#                     leds[3].low()
#                 else:
#                     leds[3].high()
#                 datapool['fast_twink_cnt'] = 0
#             datapool['fast_twink_cnt'] += 1
#         else:
#             print("led handle failed,",leds)
#         datapool['state'][leds[0]] = led_stat.unknown



box_dir_down_head = 0x1F
box_dir_down_length = 0x05

box_dir_up_head = 0x0C
box_dir_up_length = 0x09
class COMMAND:
    state= 0xF1
    light= 0xF2
    dark= 0xEE # 灭灯请求和灭灯应答功能码
    reset= 0xE0

class comm(object):
    def __init__(self, config, tx_led, rx_led):
        self.config = config
        self.ticks = config['feq']
        self.max_tick = config['feq']
        self.tx_led = tx_led
        self.rx_led = rx_led
        self.open_comm_map()
        self.com = comm_map[0]

    @staticmethod
    def open_comm_map():
        comm_map[0][3] = UART(comm_map[0][0], comm_map[0][1])

    def handle(self, datapool):
        '''uart report'''
        # 接收
        self.recv(datapool)                
        if self.ticks != 0:
            self.ticks = self.ticks - 1
            return
        self.ticks = self.max_tick
        data = comm.protocol_producer(datapool['address'], COMMAND.state, self.box_state(), self.key_state())
        print("send ", [hex(i) for i in data])
        self.com[3].write(data)
        self.tx_led.toggle()

    def protocol_producer(address, cmd, value2, value3):
        assert  cmd in [COMMAND.state, COMMAND.dark]
        result = 0x01 if cmd == COMMAND.dark else 0x00
        # data = list(raw_data)
        data = [
            box_dir_up_head,
            box_dir_up_length,
            address,
            cmd,
            result, # Result
            0x00,
            value2,
            value3,
            0x00,
            0x00,
            0x00,
        ]
        for i in data[1:-1]:
            data[-1] ^= i
        raw_data = bytes(data)
        return raw_data 

    def box_state(self):
        data2 = 0
        for i in range(button_cnt):
            if datapool['state'][i] == led_stat.light:
                data2 |= (1 << i)
            #elif datapool['state'][i] == led_stat.twink:
            #    data2 = led_stat.twink
            else:
                pass
        return data2

    def key_state(self):
        """返回按键状态"""
        data = 0
        for i in range(button_cnt):
            # data = data | (0x01 << i) if datapool['state'][i] != led_stat.dark else data
            data = data | (0x01 << i) if not datapool['key'][i] else data
        return data

    def ack(self, indexs):
        """indexs 需要应答的灯的索引或者索引列表"""
        data = 0
        if type(indexs) == list:
            pass
        elif type(indexs) == int:
            data |= (1 << indexs)
        else:
            print("args check failed",indexs)
        return data

    def recv(self, datapool):
        if not self.com[3].any():
            return
        self.rx_led.toggle()
        data = self.com[3].read(box_dir_down_length + 2)
        print("recv ", [hex(i) for i in data])
        if data[0] != box_dir_down_head or data[1] != box_dir_down_length:
            print("wifi recv failed head", [hex(i) for i in data])
            return
        if len(data) != box_dir_down_length + 2:
            print("wifi recv failed len", [hex(i) for i in data])
            return
        if data[2] != datapool['address']:
            print("wifi recv failed address", [hex(i) for i in data])
            return
        xor = 0
        for i in data[1:-1]:
            xor ^= i
        if data[-1] != xor:
            print("wifi recv failed xor", [hex(i) for i in data])
            return
        if data[3] == COMMAND.light: # 信号使能
            for i in range(button_cnt):
                if data[5] & (0x01 << i):
                    print(i)
                    # led_map[i][3].low()
                    enable(led_map[i][3])
            print("open door")
            delay(500)
            if datapool['pulse_enable'] == True:
                print("time to disable signal")
                for i in range(button_cnt):
                    if data[5] & (0x01 << i):
                        # led_map[i][3].low()  
                        disable(led_map[i][3])              
            pass
        elif data[3] == COMMAND.dark: # 信号失能
            for i in range(button_cnt):
                if data[5] & (0x01 << i):
                    disable(led_map[i][3])
                    # led_map[i][3].high()
            print("disable signal")
            #if datapool['pulse_enable'] == True:
            #    print("time to down close door")
            #    delay(500)
            #    led_map[1][3].low()
        else:
            print("check command failed ", [hex(i) for i in data])

def main():
    max_ticks, ticks = 10, 10
    run_interval = 10
    key_init(datapool, key_map)
    led_init(led_map)
    run_tmp = 30
    run_led = LED(1)
    tx_led = LED(2)
    rx_led = LED(3)
    wifi = comm(config['callbox'],tx_led,rx_led)
    while True:
        try:
            delay(5)
            if run_tmp >= run_interval:
                run_tmp = 0
                run_led.toggle()
            else:
                run_tmp += 1              
            if ticks != 0:
                ticks = ticks - 1
                continue
            ticks = max_ticks
            for i in range(button_cnt):
                datapool['last_state'][i] = datapool['state'][i]
            key_handle(datapool, key_map)
            # led_handle(datapool, led_map)
            wifi.handle(datapool)
            
            print(datapool)
            
        except Exception as e:
            print("callbox handler error ", e)
main()
