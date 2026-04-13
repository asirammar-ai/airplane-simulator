import math

class Aircraft:
    """Uçak fizik modeli ve kontrol sistemi"""
    
    def __init__(self, name="Boeing 747", x=0, y=0, altitude=0):
        """
        Uçak nesnesini başlatır
        
        Args:
            name: Uçak modeli adı
            x: X eksenindeki başlangıç pozisyonu
            y: Y eksenindeki başlangıç pozisyonu
            altitude: Başlangıç irtifaası (feet)
        """
        self.name = name
        self.x = x
        self.y = y
        self.altitude = altitude
        
        # Hız parametreleri
        self.velocity = 0  # knots (düğüm)
        self.heading = 0   # derece (0-360)
        self.pitch = 0     # eğim açısı (derece)
        self.roll = 0      # yatış açısı (derece)
        
        # Motor kontrol
        self.throttle = 0  # 0-100 (%)
        self.max_velocity = 490  # knots
        
        # Yakıt sistemi
        self.fuel = 100000  # pound
        self.max_fuel = 100000
        self.fuel_consumption_rate = 5  # pound/saniye
        
        # Kontrol yüzeyleri
        self.elevator = 0  # -1 to 1 (inişle yükselişi kontrol)
        self.aileron = 0   # -1 to 1 (yatışı kontrol)
        self.rudder = 0    # -1 to 1 (sapmazlığı kontrol)
        self.flaps = 0     # 0-40 derece
    
    def set_throttle(self, throttle):
        """Motor gücünü ayarlar (0-100%)"""
        self.throttle = max(0, min(100, throttle))
    
    def set_pitch(self, elevator_input):
        """Elevator girişini ayarlar"""
        self.elevator = max(-1, min(1, elevator_input))
    
    def set_roll(self, aileron_input):
        """Aileron girişini ayarlar"""
        self.aileron = max(-1, min(1, aileron_input))
    
    def set_heading(self, rudder_input):
        """Rudder girişini ayarlar"""
        self.rudder = max(-1, min(1, rudder_input))
    
    def set_flaps(self, flap_angle):
        """Kanatçık açısını ayarlar (0-40 derece)"""
        self.flaps = max(0, min(40, flap_angle))
    
    def update(self, dt, wind_x=0, wind_y=0, wind_z=0):
        """
        Uçak durumunu günceller
        
        Args:
            dt: Zaman adımı (saniye)
            wind_x: Rüzgar X bileşeni (knots)
            wind_y: Rüzgar Y bileşeni (knots)
            wind_z: Rüzgar Z bileşeni (knots)
        """
        # Motor gücüne dayalı hız hesaplaması
        target_velocity = (self.throttle / 100.0) * self.max_velocity
        velocity_change = (target_velocity - self.velocity) * 0.1
        self.velocity = self.velocity + velocity_change
        
        # Flap direnç etkisi
        flap_drag_factor = 1 + (self.flaps / 40.0) * 0.2
        self.velocity *= (1 - flap_drag_factor * 0.01)
        self.velocity = max(0, self.velocity)
        
        # Heading (başlık) güncellemesi - Rudder kontrol
        heading_change = self.rudder * 5 * dt
        self.heading = (self.heading + heading_change) % 360
        
        # Pitch (eğim) güncellemesi - Elevator kontrol
        pitch_change = self.elevator * 10 * dt
        self.pitch = max(-90, min(90, self.pitch + pitch_change))
        
        # Roll (yatış) güncellemesi - Aileron kontrol
        roll_change = self.aileron * 10 * dt
        self.roll = max(-180, min(180, self.roll + roll_change))
        
        # Irtifa değişimi - Pitch ve Velocity'e bağlı
        altitude_change = self.velocity * math.sin(math.radians(self.pitch)) * 101.3 * dt
        self.altitude += altitude_change
        self.altitude = max(0, self.altitude)
        
        # Konum güncelleme - Heading ve Velocity'e bağlı
        radians = math.radians(self.heading)
        x_component = self.velocity * math.cos(radians) * dt / 3600
        y_component = self.velocity * math.sin(radians) * dt / 3600
        
        # Rüzgar etkisi
        self.x += x_component + (wind_x * dt / 3600)
        self.y += y_component + (wind_y * dt / 3600)
        
        # Yakıt tüketimi
        fuel_burned = self.fuel_consumption_rate * (self.throttle / 100.0) * dt
        self.fuel = max(0, self.fuel - fuel_burned)
        
        # Yakıt biterse motoru kapat
        if self.fuel <= 0:
            self.throttle = 0
    
    def get_status(self):
        """Uçak durumunun özet bilgilerini döndürür"""
        return {
            "name": self.name,
            "position": (round(self.x, 2), round(self.y, 2)),
            "altitude": round(self.altitude, 2),
            "velocity": round(self.velocity, 2),
            "heading": round(self.heading, 2),
            "pitch": round(self.pitch, 2),
            "roll": round(self.roll, 2),
            "throttle": round(self.throttle, 2),
            "fuel": round(self.fuel, 2),
            "flaps": round(self.flaps, 2)
        }
    
    def __str__(self):
        status = self.get_status()
        return f"{self.name} - Alt: {status['altitude']}ft, Speed: {status['velocity']} kt, Fuel: {status['fuel']} lbs"