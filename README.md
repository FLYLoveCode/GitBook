# Gitbook

刷小红书的方式看 GitHub 热门项目：双列瀑布流、今日/本週/本月热门/全站页签、分类筛选、搜索、收藏（保存在浏览器本地）。

在线地址：https://flylovecode.github.io/gitbook/

## 数据更新

GitHub Actions 每天北京时间约 8 点自动抓取 GitHub Trending（daily/weekly/monthly）和全站高星项目，生成 `data.json` 并重新部署 Pages；也可以在 Actions 页手动触发 `Update data and deploy Pages`。

本地手动更新：

```sh
python3 scripts/fetch_trending.py
```

## 添加到手机桌面

iPhone Safari 打开在线地址 → 分享 → 添加到主屏幕，即可全屏使用。
