import dolphindb as ddb
import pandas as pd
from datetime import datetime

def run_chapter_3_with_verification():
    s = ddb.session()
    s.connect("localhost", 8848, "admin", "123456")
    
    db_path = "dfs://QuantDB"
    table_name = "trades"

    print("--- 步骤 1：准备 DFS 数据库与表 ---")
    script_init = f"""
    if(existsDatabase("{db_path}")){{
        dropDatabase("{db_path}")
    }}
    // 创建按天分区的数据库
    db = database("{db_path}", VALUE, 2026.01.01..2026.12.31)
    
    // 创建结构表
    schema_t = table(1:0, `time`sym`price`qty, [TIMESTAMP, SYMBOL, DOUBLE, INT])
    db.createPartitionedTable(schema_t, "{table_name}", "time")
    """
    s.run(script_init)

    print("--- 步骤 2：写入数据 ---")
    df = pd.DataFrame({
        'time': [datetime(2026, 2, 26, 10, 0, i) for i in range(10)], # 10笔数据
        'sym': ['AAPL', 'MSFT'] * 5,
        'price': [150.0 + i for i in range(10)],
        'qty': [100 * i for i in range(10)]
    })
    s.upload({"temp_df": df})
    s.run(f"""
        loadTable("{db_path}", "{table_name}").append!(temp_df)
    """)
    print("数据写入指令已发送。")

    # --- 步骤 3：验证持久化是否成功 (修正版) ---
    print("\n" + "="*40)
    print("--- 步骤 3：验证持久化是否成功 ---")
    print("="*40)

    # 1. 重连会话
    new_s = ddb.session()
    new_s.connect("localhost", 8848, "admin", "123456")

    # 2. 验证数据库
    db_exists = new_s.run(f"existsDatabase('{db_path}')")
    print(f"[验证1] 数据库 '{db_path}' 是否物理存在: {db_exists}")

    # 3. 分步获取结果，避免 dict 类型冲突
    # 获取行数
    row_count = new_s.run(f'exec count(*) from loadTable("{db_path}", "{table_name}")')
    print(f"[验证2] 持久化表中的行数: {row_count}")

    # 获取样本数据
    sample_data = new_s.run(f'select top 3 * from loadTable("{db_path}", "{table_name}")')
    print("[验证3] 读取前3条样本数据:")
    print(sample_data)

    if row_count == 10:
        print("\n✅ 恭喜！持久化验证通过。数据已安全存储。")
    else:
        print(f"\n❌ 验证异常，行数为 {row_count}，预期为 10。")    

    new_s.close()

if __name__ == "__main__":
    run_chapter_3_with_verification()