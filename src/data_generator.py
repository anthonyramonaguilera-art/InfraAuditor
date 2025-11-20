import pandas as pd
import numpy as np
import random
import os

# Configuración
NUM_SERVERS = 500
# Usamos os.path para asegurar que encuentre la ruta sin importar desde donde ejecutes
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILENAME = os.path.join(BASE_DIR, "data", "server_logs.csv")

def generate_mock_data():
    data = []
    server_types = ['t2.micro', 't2.large', 'm5.xlarge', 'c5.2xlarge']
    
    print(f"Generando datos en: {FILENAME}")
    
    for i in range(NUM_SERVERS):
        srv_id = f"SRV-{1000+i}"
        srv_type = random.choice(server_types)
        
        if random.random() < 0.20: # 20% Zombies
            cpu_usage = random.uniform(0, 5)
            ram_usage = random.uniform(10, 30)
        else:
            cpu_usage = random.uniform(5, 95)
            ram_usage = random.uniform(30, 90)

        cost_map = {'t2.micro': 10, 't2.large': 50, 'm5.xlarge': 150, 'c5.2xlarge': 400}
        cost = cost_map[srv_type]

        data.append([srv_id, srv_type, round(cpu_usage, 2), round(ram_usage, 2), cost])

    df = pd.DataFrame(data, columns=['ServerID', 'Type', 'Avg_CPU_Usage', 'RAM_Usage', 'Monthly_Cost'])
    df.to_csv(FILENAME, index=False)
    print(f"✅ SUCCESS: Data generated with {NUM_SERVERS} servers.")

if __name__ == "__main__":
    generate_mock_data()