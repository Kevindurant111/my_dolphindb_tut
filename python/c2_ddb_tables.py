import dolphindb as ddb
import pandas as pd
from datetime import datetime

def run_chapter_2():
    s = ddb.session()
    # 这里的 admin 和 123456 请确保和你启动时的设置一致
    s.connect("localhost", 8848, "admin", "123456")
    
    print("--- 练习 A：创建内存表 (兼容版) ---")
    
    # 1. 尝试直接定义。如果报错说变量已存在，说明它是持久化的，我们直接 append 即可。
    # 我们用最标准的 DDB 赋值语句
    script_init = """
    tradeData = table(1000000:0, `time`sym`price`qty`side, [TIMESTAMP, SYMBOL, DOUBLE, INT, SYMBOL]);
    """
    
    try:
        s.run(script_init)
        print("✅ 服务器内存表 'tradeData' 已准备就绪。")
    except Exception as e:
        # 如果是因为变量已存在而报错，我们打印一下，继续运行
        print(f"⚠️ 提示 (可能是变量已存在): {e}")

    # 练习 B：准备数据
    print("\n--- 练习 B：插入数据 ---")
    df = pd.DataFrame({
        'time': [datetime.now() for _ in range(5)],
        'sym': ['AAPL', 'GOOG', 'AAPL', 'MSFT', 'GOOG'],
        'price': [150.5, 2800.1, 150.6, 310.2, 2800.0],
        'qty': [100, 50, 200, 150, 80],
        'side': ['Buy', 'Sell', 'Buy', 'Buy', 'Sell']
    })

    # 上传到服务器临时变量 tmpData
    s.upload({"tmpData": df})
    
    # 将 tmpData 追加到 tradeData
    # 如果上一步 table() 报错了但表其实存在，这里依然能运行成功
    s.run("tradeData.append!(tmpData)")
    
    # 练习 C：查询
    print("\n--- 练习 C：查询分析 ---")
    res = s.run("select sym, sum(qty) as total_qty from tradeData group by sym")
    print("成交量统计结果：")
    print(res)

    s.close()

if __name__ == "__main__":
    run_chapter_2()