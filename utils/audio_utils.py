"""
Windows Volume Control Wrapper
"""
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


class SystemVolume:
    """Encapsulates system volume interface, supports 0~1 ratio setting"""
    def __init__(self):
        try:
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            self.volume = cast(interface, POINTER(IAudioEndpointVolume))

            vol_range = self.volume.GetVolumeRange()
            self.min_vol = vol_range[0]
            self.max_vol = vol_range[1]
            print("[INFO] Audio interface initialized successfully")
        except Exception as e:
            print(f"[ERROR] Audio interface initialization failed: {e}")
            raise SystemExit("Volume control requires physical Windows sound card environment - remote desktop/cloud machines will fail!")

    def set_level(self, ratio: float):
        """
        Set volume level by ratio
        
        ratio: 0.0 ~ 1.0
        """
        level = self.min_vol + ratio * (self.max_vol - self.min_vol)
        self.volume.SetMasterVolumeLevel(level, None)