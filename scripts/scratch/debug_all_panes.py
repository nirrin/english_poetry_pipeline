from playwright.sync_api import sync_playwright
from pathlib import Path

def check_all_panes():
    html_path = Path("/var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html").resolve()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(html_path.as_uri(), wait_until="load")

        tabs = page.locator(".tab-btn")
        count = tabs.count()
        print("Total tabs found:", count)

        for i in range(count):
            tab = tabs.nth(i)
            tab_text = " ".join(tab.text_content().split())
            tab.click()
            page.wait_for_timeout(300)

            info = page.evaluate("""() => {
                const activePane = document.querySelector(".view-pane.active");
                if (!activePane) return { error: "No active pane" };

                const paneW = activePane.clientWidth;
                const paneScrollW = activePane.scrollWidth;

                const overflowing = Array.from(activePane.querySelectorAll("*"))
                    .filter(el => el.scrollWidth > el.clientWidth && el.clientWidth > 0 && !["svg", "g"].includes(el.tagName.toLowerCase()))
                    .map(el => ({
                        tag: el.tagName,
                        id: el.id,
                        className: String(el.className),
                        clientW: el.clientWidth,
                        scrollW: el.scrollWidth,
                        overflowX: window.getComputedStyle(el).overflowX
                    }));

                return {
                    paneId: activePane.id,
                    paneW,
                    paneScrollW,
                    overflowingCount: overflowing.length,
                    overflowing: overflowing.slice(0, 5)
                };
            }""")
            p_id = info.get("paneId")
            p_w = info.get("paneW")
            p_sw = info.get("paneScrollW")
            p_ov = info.get("overflowingCount")
            print(f"Tab {i+1} [{tab_text[:40]}]: pane={p_id}, W={p_w}, scrollW={p_sw}, overflowing={p_ov}")
            if p_ov and p_ov > 0:
                for o in info["overflowing"]:
                    t = o["tag"]
                    cid = o["id"]
                    cls = o["className"][:25]
                    cw = o["clientW"]
                    sw = o["scrollW"]
                    ox = o["overflowX"]
                    print(f"    -> {t}#{cid}.{cls}: clientW={cw}, scrollW={sw}, overflowX={ox}")

        browser.close()

if __name__ == "__main__":
    check_all_panes()
