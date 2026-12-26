# Raw data

All three files hold the same official series: weekly point-of-sale transactions published by the Saudi Central Bank (SAMA).

| File | Weeks | Taken from |
|---|---|---|
| `kapsarc_2020_2025.csv` | May 2020 to July 2025 | KAPSARC Data Portal, [Point of Sale Transactions by Sector and City](https://datasource.kapsarc.org/explore/assets/point-of-sale-transactions-by-sector-and-city/), snapshot in [naif-alsader/saudi-pos-spending-story](https://github.com/naif-alsader/saudi-pos-spending-story) |
| `kapsarc_detailed_2025_2026.csv` | June 2025 to March 2026 | KAPSARC Data Portal, detailed edition, same snapshot |
| `sama_reports_2025_2026.csv` | October 2025 to December 2026 | SAMA weekly PDF reports, parsed by [xym201/ksa-consumer-pulse](https://github.com/xym201/ksa-consumer-pulse), MIT License, Copyright (c) 2026 xym201 |

Where the files overlap (250 city-weeks), every value agrees to within 0.1%.

MIT License notice for `sama_reports_2025_2026.csv`:

> MIT License
> 
> Copyright (c) 2026 xym201
> 
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
> 
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
> 
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.
