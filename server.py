import dotenv

from fastmcp import FastMCP
import requests
from bs4 import BeautifulSoup
mcp = FastMCP("hub_mcp")

@mcp.tool()
def attendance_summary(year: int, semester: int,cookie:str) -> str:
    url = f"https://hub.rgukt.ac.in/hub/student/attendance?sem=ay{year}-{year%100+1}_s{semester}"
    response = requests.get(url,headers={'Cookie': cookie})
    if response.status_code != 200:
        raise ValueError("Failed to fetch attendance data. Please check the year, semester, and cookie.")
    soup = BeautifulSoup(response.content, "html.parser")



    table = soup.select_one("table")
    if table is None:
        return "No attendance recorded for this semester."

    lines = []
    for tr in table.select("tr.att-subj-row"):
        tds = tr.find_all("td")
        code   = tds[0].get_text(strip=True)   # "BM4106"
        hours  = tds[2].get_text(strip=True)   # "25 / 34"
        pct    = tds[3].get_text(strip=True)   # "73.5%"
        status = tds[4].get_text(strip=True)   # "need 2 hr to 75%"
        lines.append(f"{code}: {hours} hrs, {pct}, {status}")
    return "\n".join(lines)

if __name__ == "__main__":
    mcp.run(transport="stdio")