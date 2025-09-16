import csv

def save_report(results, keyword, filename="phishing_report.csv"):
    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Domain", "IP", "SSL Valid", "SSL Issuer", "Registrar", "Registration Date","Email","Country", "Simalrity Index","Key Word Matching"])
        for row in results:
            keyword_flag = "Yes" if keyword and keyword.lower() in row["domain"].lower() else "No"
            writer.writerow([
                row["domain"],
                row["ip"],
                row["ssl_valid"],
                row["ssl_issuer"],
                row["registrar"],
                row["reg_date"],
                row["email"],
                row["country"],
                row["similarity"],
                keyword_flag
            ])
