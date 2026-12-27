# Add additional imports if needed

from bisect import bisect
import re
import netaddr
import pandas as pd

# Load IP-to-location data
ips = pd.read_csv("ip2location.csv")


def lookup_region(ip):
    """
    Given an IP address (string), return its region.
    Steps:
    - Clean the IP (replace letters with 0)
    - Convert to integer using netaddr.IPAddress
    - Use bisect on ips["low"] to find the index
    - Return the corresponding region
    """
    
    ip = re.sub(r"[a-zA-Z]", "0", ip)
    ip = int(netaddr.IPAddress(ip))
    idx = bisect(ips["low"], ip) - 1
    return ips.iloc[idx]["region"]





class Filing:
    def __init__(self, html):
        self.dates = re.findall(r"\b(?:19|20)\d{2}-\d{2}-\d{2}\b", html)
        
        sic_match = re.search(r"SIC=(\d{3,4})", html)
        self.sic = int(sic_match.group(1)) if sic_match else None
        
        self.addresses = []
        for addr_html in re.findall(r'<div class="mailer">(.*?)</div>', html, re.DOTALL):
            lines = []
            for span in re.findall(r'<span class="mailerAddress">(.*?)</span>', addr_html, re.DOTALL):
                clean_line = re.sub(r"<.*?>", "", span).strip()
                if clean_line:
                    lines.append(clean_line)
            if lines:
                self.addresses.append("\n".join(lines))



    def state(self):
        for addr in self.addresses:
            match = re.search(r"\b([A-Z]{2})\s+\d{5}", addr)
            if match:
                return match.group(1)
        return None
