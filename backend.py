from flask import Flask, request, jsonify
from flask_cors import CORS
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

app = Flask(__name__)
CORS(app)

# ✅ Home route (for testing)
@app.route("/")
def home():
    return "Backend is running ✅"


# ✅ Main API
@app.route("/get-cases", methods=["POST"])
def get_cases():
    data = request.json
    keyword = data.get("keyword", "")

    # 🔥 Chrome setup (fast + headless)
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 20)

    try:
        # 🔐 LOGIN
        driver.get("https://www.taxsutra.com/user/login")

        wait.until(EC.presence_of_element_located((By.NAME, "name"))).send_keys("abhijeet.mane@pwandaffiliates.com")
        driver.find_element(By.NAME, "pass").send_keys("Tax@1234")
        driver.find_element(By.ID, "edit-submit").click()

        # ⚠️ FORCE LOGIN (if appears)
        try:
            force_btn = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.ID, "edit-reset"))
            )
            force_btn.click()
        except:
            pass

        # 🚀 DIRECT SEARCH (FAST & ACCURATE)
        url = f"https://www.taxsutra.com/tp/alert-rulings?search_api_fulltext={keyword}"
        driver.get(url)

        wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".views-row")))

        # 🔄 LOAD MORE (scroll)
        for _ in range(3):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

        cases = driver.find_elements(By.CSS_SELECTOR, ".views-row")

        results = []

        for case in cases[:15]:
            try:
                title_el = case.find_element(By.CSS_SELECTOR, "h3 a")
                title = title_el.text
                link = title_el.get_attribute("href")

                date = case.find_element(By.CSS_SELECTOR, ".articleDate").text
                court = case.find_element(By.CSS_SELECTOR, ".judiciaryLevel").text

                # optional fields
                try:
                    citation = case.find_element(By.XPATH, ".//li[contains(., 'Citation')]").text
                except:
                    citation = ""

                try:
                    taxpayer = case.find_element(By.XPATH, ".//li[contains(., 'Tax Payer')]").text
                except:
                    taxpayer = ""

                results.append({
                    "name": title,
                    "date": date,
                    "court": court,
                    "citation": citation,
                    "taxpayer": taxpayer,
                    "link": link
                })

            except Exception as e:
                print("Error parsing case:", e)

        return jsonify(results)

    except Exception as e:
        return jsonify({"error": str(e)})

    finally:
        driver.quit()


if __name__ == "__main__":
    app.run(debug=True)