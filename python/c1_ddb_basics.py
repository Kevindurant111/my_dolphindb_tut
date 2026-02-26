import dolphindb as ddb
import pandas as pd
import numpy as np

def run_chapter_1():
    # 1. 建立会话 (Session)
    # DolphinDB 采用 Session 机制，每个连接都有独立的内存空间
    s = ddb.session()
    
    # 连接参数：IP, 端口, 用户名, 密码
    # 默认单机版端口通常为 8848
    success = s.connect("localhost", 8848, "admin", "123456")
    
    if success:
        print("✅ 成功连接到 DolphinDB 服务器！")
    else:
        print("❌ 连接失败，请检查服务器是否启动或端口是否正确。")
        return

    # ---------------------------------------------------------
    # 练习 A：在服务器端执行脚本
    # ---------------------------------------------------------
    print("\n--- 练习 A：服务器端计算 ---")
    
    # 就像在 C++ 中调用远程函数一样，run() 会把字符串发给服务器编译执行
    res = s.run("1 + 2 * 3")
    print(f"服务器端计算结果 (1 + 2 * 3): {res}")

    # 定义服务器端变量
    # 注意：这些变量存在于服务器的内存里，而不是你的 Python 内存里
    s.run("v = [1.5, 2.7, 3.9]") 
    s.run("v_sum = sum(v)")
    
    # 获取服务器变量的值回到 Python
    remote_sum = s.run("v_sum")
    print(f"服务器端变量 v_sum 的值: {remote_sum}")

    # ---------------------------------------------------------
    # 练习 B：数据上传（Upload）
    # ---------------------------------------------------------
    print("\n--- 练习 B：数据从 Python 传向服务器 ---")
    
    # 假设你在 Python 里通过算法算出了一个复杂的列表
    local_list = [i for i in range(100) if i % 7 == 0]
    
    # 使用 upload 函数将 Python 变量推送到服务器，并命名为 'server_list'
    s.upload({"server_list": local_list})
    
    # 现在可以在服务器端对这个 'server_list' 进行操作了
    # 比如：计算这个列表的平均值
    avg_val = s.run("avg(server_list)")
    print(f"Python 列表上传后，在服务器计算的平均值: {avg_val}")

    # ---------------------------------------------------------
    # 练习 C：理解向量化操作 (Vectorization)
    # ---------------------------------------------------------
    print("\n--- 练习 C：向量化操作 ---")
    
    # DolphinDB 擅长处理向量，类似于 NumPy，但语法更像 SQL
    # 创建一个 1 到 10 的向量，并计算其滑动平均 (Moving Average)
    s.run("vec = 1..10")
    # mavg(vec, 3) 表示窗口大小为 3 的滑动平均
    ma_result = s.run("mavg(vec, 3)")
    print(f"服务器端计算的滑动平均 (Window=3):\n{ma_result}")

    # ---------------------------------------------------------
    # 结束会话
    # ---------------------------------------------------------
    s.close()
    print("\n会话已关闭。")

if __name__ == "__main__":
    run_chapter_1()