import numpy as np
import serial
import time
import threading

class RobotControl:
    def __init__(self, port, baudrate=9600):
        self.ser = serial.Serial(port, baudrate, timeout=1)
        time.sleep(2)

    def robot_motion(self, intent, time, cancellation):
        match intent:
            case "Greeting":
                data_arrays = [["G",0,0,0,0]] + [["G",0,0,180,0], ["G",0,0,180,90]]*time + [["G",0,0,0,0]]
            case "Goodbye":
                data_arrays = [["G",0,0,0,0]] + [["G",0,0,180,0], ["G",0,0,180,90]]*time + [["G",0,0,0,0]]
            case "Asking":
                data_arrays = [
                    ["G", 0, 0, 0, 0],
                    ["G", 0, 0, 0, 0],
                ]
            case "Else":
                data_arrays = [
                    ["G", 0, 0, 0, 0],
                    ["G", 0, 0, 0, 0],
                ]
            case "Starting":
                data_arrays = [
                    ["G", 0, 0, 0, 0],
                    ["G", 0, 0, 0, 0],
                ]
        self._send_data(data_arrays, cancellation)

    def _send_data(self, data_arrays, cancellation):
        try:
            if cancellation.is_set():
                #cancellation.clear()
                print("Hủy lệnh chuyển động.")
                array_bytes = self._convert_data([["G", 0, 0, 0, 0], ["G", 0, 0, 0, 0]])
                self.ser.write(array_bytes)
                time.sleep(2)
                return
            for data_array in data_arrays:
                array_bytes = self._convert_data(data_array)
                self.ser.write(array_bytes)
                if cancellation.wait(2):
                    return 
        except KeyboardInterrupt:
            print("\nDừng giao tiếp do người dùng.")

    def _convert_data(self, array):
        # Chuyển đổi mảng sang dạng byte
        byte_array = bytearray()
        for item in array:
            if isinstance(item, str):  # Nếu là ký tự
                byte_array.append(ord(item))
            elif isinstance(item, int):  # Nếu là số nguyên
                byte_array.append(item)
            else:
                raise ValueError("Mảng chỉ được chứa ký tự hoặc số nguyên!")
        return byte_array

    def inverse_kinematic(self, right_pos=[0, -29, -20], left_pos=[0, 29, -20]):
        theta2R = np.rad2deg(np.arcsin((right_pos[1]+29)/-20)).tolist()
        theta1R = np.rad2deg(np.arctan2(right_pos[0], -right_pos[2])).tolist()
        theta2L = np.rad2deg(np.arcsin((left_pos[1]-29)/20)).tolist()
        theta1L = np.rad2deg(np.arctan2(left_pos[0], -left_pos[2])).tolist()

        right_arm = [int(theta1R), int(theta2R)]
        left_arm = [int(theta1L), int(theta2L)]

        self._send_data([["G", 0, 0, 0, 0], ["G"] + left_arm + right_arm], threading.Event())

    def close(self):
        self.ser.close()


if __name__ == "__main__":
    # Ví dụ sử dụng để kiểm tra
    control = RobotControl(port='COM4', baudrate=9600)
    
    control.robot_motion("Asking", threading.Event())

