# simulator_smart_office.py
# Simulador de sensores para Smart Office
# Gera dados para temperatura (°C), luminosidade (lux) e ocupação (0/1)
# Execução: python3 simulator_smart_office.py

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate(start, end, freq='15T'):
    rng = pd.date_range(start=start, end=end, freq=freq, closed='left')
    rows = []
    # define sensors
    temp_sensors = ['temp_1','temp_2','temp_3']
    lux_sensors = ['lux_1','lux_2','lux_3']
    occ_sensors = ['occ_1','occ_2','occ_3','occ_4','occ_5']

    for ts in rng:
        hour = ts.hour + ts.minute/60.0
        # temperature baseline with daily sinusoid (colder at night)
        base_temp = 21 + 3*np.sin((hour/24.0)*2*np.pi - np.pi/2)
        for s in temp_sensors:
            temp = np.round(base_temp + np.random.normal(0,0.5),2)
            rows.append({'timestamp':ts, 'sensor_id':s, 'type':'temperature','value':temp})

        # luminosity: high during day hours (approx 7-18), near 0 at night
        for s in lux_sensors:
            if 7 <= ts.hour < 19:
                lux = max(0, np.round(200 + 800*np.sin((hour-7)/12.0*np.pi) + np.random.normal(0,50)))
            else:
                lux = max(0, np.round(np.random.normal(0,1)))
            rows.append({'timestamp':ts, 'sensor_id':s, 'type':'luminosity','value':lux})

        # occupancy: probability depends on weekday and hour
        for s in occ_sensors:
            weekday = ts.weekday()  # 0=Monday
            if weekday < 5:  # weekday
                if 9 <= ts.hour < 17:
                    p = 0.7
                elif 7 <= ts.hour < 9 or 17 <= ts.hour < 19:
                    p = 0.3
                else:
                    p = 0.05
            else:  # weekend
                if 10 <= ts.hour < 16:
                    p = 0.2
                else:
                    p = 0.02
            occ = 1 if np.random.rand() < p else 0
            rows.append({'timestamp':ts, 'sensor_id':s, 'type':'occupancy','value':int(occ)})
    return pd.DataFrame(rows)

if __name__ == "__main__":
    start = '2025-09-21 00:00:00'
    end = '2025-09-28 00:00:00'
    df = generate(start, end, freq='15T')
    df.to_csv('smart_office_data.csv', index=False)
    print("Arquivo 'smart_office_data.csv' gerado com", len(df), "linhas.")
