''' sn74hc165 并行输入串行输出 芯片驱动文件'''
from pyb import Pin
import time

class Sn74():
    def __init__(self, data_pin, load_pin, clock_pin):
        self.stat = 0
        self.load = Pin(load_pin, Pin.OUT_PP)
        self.clock = Pin(clock_pin, Pin.OUT_PP)
        self.data = Pin(data_pin, Pin.IN, Pin.PULL_UP)
        pass

    def read(self):
        cnt = 7
        self.stat = 0
        self.reset()
        self.load.low()
        self.load.high()
        self.stat = (self.stat << 1) | (self.data.value() & 0x01)
        for i in range(cnt):
            self.clock.low()
            Sn74.sleep(1)
            self.clock.high()
            Sn74.sleep(1)
            self.stat = (self.stat << 1) | (self.data.value() & 0x01)
        # print("sn74 stat is", hex(self.stat))
        return self.stat & 0xff

    @staticmethod
    def sleep(i):
        if i < 0:
            return 0
        while(i):
            i = i - 1

    def reset(self):
        self.clock.high()
        self.load.high()
        Sn74.sleep(2)

# 以下没用
    def access(self):
        self.clock.low()
        Sn74.sleep(1)
        self.clock.high()
        Sn74.sleep(1)
        self.stat = (self.stat << 1) | (self.data.value() & 0x01)
# 
    def load(self):
        self.load.low()
        # Sn74.sleep(2)
        self.load.high()
        # Sn74.sleep(2)  
    pass

def hello():
    switch_map = [
       [
            # 标号        描述  
            ['X17',    'data'],   
            ['X18',    'load'],
            ['X19',    'clock'],
       ],
       
    ]
    switch_map.append(Sn74(switch_map[0][0][0],switch_map[0][1][0],switch_map[0][2][0]))
    # switch = Sn74('X17','X18','X19')
    stat = switch_map[1].read()
    print(hex(stat))

def hello3():
    load = Pin('X18', Pin.OUT_PP)
    clock = Pin('X19', Pin.OUT_PP)
    data = Pin('X17', Pin.IN, Pin.PULL_UP)
    stat = 0
    load.low()
    load.high()
    print(data.value())
    for i in range(7):
        clock.low()
        my_sleep(1)
        clock.high()
        print(data.value())

def my_sleep(i):
    while(i):
        i = i - 1
# 
def hello1():
    load = Pin('X18', Pin.OUT_PP)
    clock = Pin('X19', Pin.OUT_PP)
    data = Pin('X17', Pin.IN, Pin.PULL_UP)

    load.high()
    my_sleep(2)
    load.low()
    my_sleep(2)
    load.high()

    my_sleep(2)
    clock.low()
    print(data.value())
    my_sleep(2)
    clock.high()

    my_sleep(1)
    print(data.value())
    my_sleep(1)
    clock.low()
    my_sleep(2)
    clock.high() 

    my_sleep(1)
    print(data.value())
    my_sleep(1)
    clock.low()
    my_sleep(2)
    clock.high()

    my_sleep(1)
    print(data.value())
    my_sleep(1)
    clock.low()
    my_sleep(2)
    clock.high()

    my_sleep(1)
    print(data.value())
    my_sleep(1)
    clock.low()
    my_sleep(2)
    clock.high()

    time.sleep_us(1)
    print(data.value())
    my_sleep(1)
    clock.low()
    my_sleep(2)
    clock.high()

    time.sleep_us(1)
    print(data.value())
    my_sleep(1)
    clock.low()
    my_sleep(2)
    clock.high()

    time.sleep_us(1)
    print(data.value())
    my_sleep(1)
    clock.low()
    my_sleep(2)
    clock.high()        
    # time.sleep_ns(1)

    #time.sleep(10)


hello()
