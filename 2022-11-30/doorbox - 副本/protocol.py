import json
import struct



box_min_len = 5
box_max_len = 500
box_protocol_size = 6

box_id_head = 0
box_id_end = -1
box_id_sizeh = 1
box_id_sizel = 2
box_id_type = 3
box_id_addr = 4
box_id_datas = 5

box_value_type = 0x02
box_value_addr = 0x01

box_key_cmd = "command"
box_val_cmd_stat = "STATUS"
box_val_cmd_on = "TURNON"
box_val_cmd_off = "TURNOFF"

box_key_button = "button"
box_key_light = "light"
box_key_stat = "status"

box_dir_up = 0x0E #上行 按钮盒到上位机
box_dir_down = 0x1E #下行 上位机到按钮盒
box_value_end = 0xbb

box_value_light = 0
box_value_low = 1

button_cnt = 1
box_status = [0 ,0 ,0 ,0 ,0 ,0 ,0 ,0 ,]
box_button = [0 ,0 ,0 ,0 ,0 ,0 ,0 ,0 ,]
led_id = [0 ,0 ,0 ,0 ,0 ,0 ,0 ,0 ,]
# leder = [0 ,0 ,0 ,0 ,0 ,0 ,0 ,0 ,]
# button_id = [0 ,0 ,0 ,0 ,0 ,0 ,0 ,0 ,]
buttoner = [0 ,0 ,0 ,0 ,0 ,0 ,0 ,0 ,]

def protocol_check(data):
    if not data:
        raise Exception("Invalid data! {data}")
    if len(data) < box_min_len or len(data) > box_max_len:
        print("len=%d should between %d %d" % (len(data) ,box_min_len ,box_max_len))
        raise Exception("Invalid data! {data}")
    if data[box_id_head] != box_dir_up and data[box_id_head] != box_dir_down and data[box_id_end] != box_value_end:
        raise Exception("Invalid data! head check failed. {}".format(data))
    if data[box_id_head] == box_dir_up:
        print("recv msg from box to PC")
    if data[box_id_type] != box_value_type:
        print("type check failed")
        raise Exception("Invalid data! {data}")
    size = data[box_id_sizeh] << 8 | data[box_id_sizel]
    fact_size = len(data) - box_id_type
    if size != fact_size:
        print("size %d should be %d" %(size ,fact_size))
        raise Exception("Invalid data! {data}")
    return 0

def protocol_consumer(data):
    check = protocol_check(data)
    if check:
        print("data check return %d,dump it" %(check))
    jsdata = data[box_id_datas:box_id_end]
    process_js(jsdata)
    pass

def process_js(jsdata):
    pass

def generate_stat_js(butter ):
    if not isinstance(butter[0] ,button):
        return -1
    #cnt = len(butter)
    box_button = [butter[i].push for i in range(len(butter))]
    box_status = [butter[i].cur_stat.value for i in range(len(butter))]
    # for i in range(cnt):
    #     box_button[i] = butter[i].cur_stat.value
    #     box_status[i] = butter[i].led.stat.value

    data = dict()
    data[box_key_cmd] = box_val_cmd_stat
    data[box_key_button] = box_button
    data[box_key_stat] = box_status
    jadata = json.dumps(data)
    return jadata
#val_cmd :box_val_cmd_on or box_val_cmd_off
#stat : 0 or 1
#generate_ctl_js(box_val_cmd_on,0)
#generate_ctl_js(box_val_cmd_on,1)
#generate_ctl_js(box_val_cmd_off,0)
#generate_ctl_js(box_val_cmd_off,1)
def generate_ctl_js(val_cmd ,stat):
    data=dict()
    data[box_key_cmd] = val_cmd
    data[box_key_light] = stat
    jsdata = json.dumps(data)
    return jsdata
#generate_ack_js(box_val_cmd_on)
#generate_ack_js(box_val_cmd_off)
#根据返回值进行确认
def generate_ack_js(val_cmd, butter, key, ret):
    box_status = [0 for i in range(len(butter))]
    box_status[key] = ret
    data=dict()
    data[box_key_cmd] = val_cmd
    data[box_key_stat] = box_status
    jsdata = json.dumps(data)
    return jsdata
    pass

def protocol_producer(address ,dir ,data):
    if dir != box_dir_up and dir != box_dir_down:
        print("args check failed")
    # datalen
    data_len = len(data)
    total_size = box_protocol_size + data_len
    val_size = total_size - box_id_type
    size_h = val_size >> 8
    size_l = val_size & 0xff

    fmt = 'BBBBB%dsB'%len(data)
    raw_data = struct.pack(
        fmt,
        box_dir_up,
        size_h,
        size_l,
        box_value_type,
        address,
        data,
        box_value_end,
    )
    return raw_data

