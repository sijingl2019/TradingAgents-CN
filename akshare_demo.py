import akshare as ak

def main():
    print("获取平安银行（000001）的历史日线数据...")
    # 获取历史A股K线数据
    stock_zh_a_hist_df = ak.stock_zh_a_hist(
        symbol="000001", 
        period="daily", 
        start_date="20230101", 
        end_date="20231022", 
        adjust=""
    )
    print(stock_zh_a_hist_df.head())
    print("\n" + "="*50 + "\n")

    print("获取当前A股实时行情数据（前5只）...")
    # 获取A股实时行情数据
    stock_zh_a_spot_em_df = ak.stock_zh_a_spot_em()
    print(stock_zh_a_spot_em_df.head())

if __name__ == "__main__":
    main()
