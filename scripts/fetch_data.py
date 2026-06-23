#!/usr/bin/env python3
"""
AI产业链 · 世界竞争格局全局分析 — 数据更新脚本
从腾讯财经API批量拉取A股标的实时行情，输出 data.json

运行方式: python scripts/fetch_data.py
输出:     data.json
"""

import json, os, sys, time

try:
    import requests
except ImportError:
    os.system(f"{sys.executable} -m pip install requests")
    import requests

# ===== 配置 =====
# 所有91个标的代码（带前缀：sh沪市/sz深市）
STOCK_CODES = [
    'sz000936','sz000938','sz000977','sz000988','sz001389',
    'sz002049','sz002156','sz002185','sz002222','sz002281',
    'sz002335','sz002364','sz002371','sz002409','sz002436',
    'sz002463','sz002475','sz002518','sz002837','sz002851',
    'sz002897','sz002916',
    'sz300054','sz300223','sz300249','sz300308','sz300346',
    'sz300383','sz300394','sz300442','sz300474','sz300475',
    'sz300476','sz300499','sz300502','sz300548','sz300567',
    'sz300570','sz300604','sz300655','sz300661','sz300666',
    'sz300738','sz300870','sz300936','sz300990',
    'sz301018','sz301095','sz301165','sz301269','sz301308',
    'sh600160','sh600183','sh600584','sh600641','sh600667',
    'sh600895','sh601138',
    'sh603019','sh603186','sh603220','sh603496','sh603650',
    'sh603690','sh603881','sh603890','sh603986','sh605358',
    'sh688008','sh688012','sh688019','sh688037','sh688041',
    'sh688048','sh688052','sh688072','sh688082','sh688106',
    'sh688120',
    'sh688123','sh688126','sh688200','sh688206','sh688234',
    'sh688256','sh688268','sh688313','sh688361','sh688385',
    'sh688432','sh688498','sh688502','sh688515','sh688521',
    'sh688536','sh688629','sh688702',
    'sz872808',
]

# 腾讯财经API字段索引（~分隔，0基）
# 3=最新价, 31=涨跌额, 32=涨跌幅(%), 38=换手率(%)
# 39=动态市盈率, 44=流通市值, 45=总市值, 46=市净率
# 62=年初至今涨跌幅(%)
FIELDS = {
    'price': 3, 'change': 32, 'turnover': 38,
    'pe': 39, 'mkt_cap': 45, 'pb': 46,
    'yearChange': 62
}

USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
    'AppleWebKit/537.36 (KHTML, like Gecko) '
    'Chrome/120.0.0.0 Safari/537.36'
)


def fetch_batch(codes_batch):
    """拉取一批股票的行情"""
    url = 'http://qt.gtimg.cn/q=' + ','.join(codes_batch)
    try:
        resp = requests.get(url, headers={'User-Agent': USER_AGENT}, timeout=10)
        resp.encoding = 'gbk'
        return resp.text
    except Exception as e:
        print(f"[WARN] 批量请求失败: {e}")
        return ''


def parse_response(text):
    """解析腾讯财经API返回的文本"""
    results = {}
    if not text:
        return results
    for line in text.strip().split(';'):
        line = line.strip()
        if not line or '="' not in line:
            continue
        try:
            # 格式: v_sz000001="...~...~...";
            code_raw = line.split('=')[0].strip()
            code = code_raw.replace('v_', '')
            values = line.split('="')[1].rstrip('";').split('~')
            results[code] = values
        except Exception:
            continue
    return results


def extract_field(values, idx):
    """安全提取字段值"""
    if idx < len(values) and values[idx] and values[idx] != '':
        return values[idx]
    return None


def main():
    result = {
        'meta': {
            'updatedAt': time.strftime('%Y-%m-%d %H:%M:%S'),
            'source': '腾讯财经 (qt.gtimg.cn)',
            'totalStocks': len(STOCK_CODES),
            'successCount': 0
        },
        'stocks': []
    }

    success = 0
    fail = 0

    # 分3批请求，每批约30个
    batch_size = 30
    for i in range(0, len(STOCK_CODES), batch_size):
        batch = STOCK_CODES[i:i+batch_size]
        raw = fetch_batch(batch)
        parsed = parse_response(raw)

        for code in batch:
            vals = parsed.get(code, [])
            if not vals or len(vals) < 63:
                fail += 1
                result['stocks'].append({
                    'code': code[2:],  # 去掉 sz/sh 前缀
                    'status': 'error',
                    'price': '—', 'change': '—', 'turnover': '—',
                    'pe': '—', 'pb': '—'
                })
                continue

            price = extract_field(vals, 3)
            change = extract_field(vals, 32)
            turnover = extract_field(vals, 38)
            pe = extract_field(vals, 39)
            pb = extract_field(vals, 46)
            year_change = extract_field(vals, 62)

            success += 1
            result['stocks'].append({
                'code': code[2:],
                'status': 'ok',
                'price': price or '—',
                'change': change or '—',
                'turnover': turnover or '—',
                'pe': pe or '—',
                'pb': pb or '—',
                'yearChange': year_change or '—'
            })

        time.sleep(0.5)  # 批次间隔

    result['meta']['successCount'] = success
    result['meta']['failCount'] = fail

    # 写入 data.json
    output_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'data.json'
    )
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"[OK] 更新完成: 成功{success}只, 失败{fail}只")
    print(f"[OK] 输出: {output_path}")


if __name__ == '__main__':
    main()
