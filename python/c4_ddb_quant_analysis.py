import dolphindb as ddb
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def run_chapter_4():
    s = ddb.session()
    s.connect("localhost", 8848, "admin", "123456")
    
    db_path = "dfs://QuantDB"
    table_name = "trades"

    print("--- 步骤 1：生成大规模模拟 Tick 数据 ---")
    # 为了看到聚合效果，我们生成 1000 笔随机交易数据
    n = 1000
    df = pd.DataFrame({
        'time': [datetime(2026, 2, 26, 9, 30, 0) + timedelta(seconds=i*2) for i in range(n)],
        'sym': np.random.choice(['AAPL', 'TSLA'], n),
        'price': np.random.uniform(150, 160, n),
        'qty': np.random.randint(10, 100, n)
    })
    
    # 写入 DFS 表
    s.upload({"temp_tick": df})
    s.run(f'loadTable("{db_path}", "{table_name}").append!(temp_tick)')
    print(f"已存入 {n} 笔模拟 Tick 数据。")

    # ---------------------------------------------------------
    # 练习 A：计算 1 分钟 K 线 (OHLC)
    # ---------------------------------------------------------
    print("\n--- 练习 A：生成 1 分钟 K 线 ---")
    
    # bar(time, 60s) 是 DDB 的黑科技，自动将时间对齐到分钟
    ohlc_script = f"""
        t = loadTable("{db_path}", "{table_name}")
        select 
            first(price) as open, 
            max(price) as high, 
            min(price) as low, 
            last(price) as close, 
            sum(qty) as volume
        from t
        group by bar(time, 60s) as minute, sym
    """
    ohlc_res = s.run(ohlc_script)
    print("1 分钟 K 线结果 (前 5 行):")
    print(ohlc_res.head())

    # ---------------------------------------------------------
    # 练习 B：计算移动平均线 (MA)
    # ---------------------------------------------------------
    print("\n--- 练习 B：计算价格的 5 周期移动平均线 ---")
    
    # mavg 是向量化函数，配合 context by 可以按股票分别计算
    ma_script = f"""
        t = loadTable("{db_path}", "{table_name}")
        select 
            time, sym, price,
            mavg(price, 5) as MA5
        from t
        context by sym
        limit 10
    """
    ma_res = s.run(ma_script)
    print("移动平均线计算结果:")
    print(ma_res)

    s.close()

if __name__ == "__main__":
    run_chapter_4()