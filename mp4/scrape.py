'''
Important!
Enter your full name (as it appears on Canvas) and NetID.  
If you are working in a group (maximum of 3 members), include the full names and NetIDs of all your partners.  
If you're working alone, enter `None` for the partner fields.
'''

'''
Project: MP4
Student 1: Chenru Wang, cwang975
Student 2: None, None
Student 3: None, None
'''

# Add additional imports if needed

from collections import deque
from io import StringIO
import time
import requests
import pandas as pd
from selenium.webdriver.common.by import By


class GraphSearcher:
    def __init__(self):
        self.visited = set()
        self.order = []

    def visit_and_get_children(self, node):
        """ 
        Leave this method as is! It will be over-written the child classes
        Each child class should perform the following:
            Record the node value in self.order AND return its children
            parameter: node
            return: children of the given node
        """
        raise Exception("must be overridden in sub classes -- don't change me here!")

    def dfs_search(self, node):
        # 1. clear out visited set and order list
        self.visited = set()
        self.order = []
        # 2. start recursive search by calling dfs_visit
        self.dfs_visit(node)

    def dfs_visit(self, node):
        # 1. if this node has already been visited, just `return` (no value necessary)
        if node in self.visited:
            return
        # 2. mark node as visited by adding it to the set
        self.visited.add(node)
        # 3. call self.visit_and_get_children(node) to get the children
        children = self.visit_and_get_children(node)
        # 4. in a loop, call dfs_visit on each of the children
        for child in children:
            self.dfs_visit(child)
        
    def bfs_search(self, node):
        # TODO: implement bfs
        self.visited = set()
        self.order = []
        
        queue = deque([node])
        
        self.visited.add(node)
        
        while len(queue) > 0:
            curr_node = queue.popleft()
            children = self.visit_and_get_children(curr_node)
            for child in children:
                if child not in self.visited:
                    self.visited.add(child)
                    queue.append(child)


class MatrixSearcher(GraphSearcher):
    def __init__(self, df):
        super().__init__()
        self.df = df

    def visit_and_get_children(self, node):
        # TODO: Record the node value in self.order
        self.order.append(node)
        children = []
        # TODO: use `self.df` to determine what children the node has and append them
        for child_node, has_edge in self.df.loc[node].items():
            if has_edge == 1:
                children.append(child_node)
        return children


class FileSearcher(GraphSearcher):
    def __init__(self):
        super().__init__()

    def visit_and_get_children(self, node):
        # TODO: open the file in file_nodes, then parse the value and children
        file_path = "file_nodes/" + node
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
        # TODO: record value in self.order
        node_value = lines[0]
        if len(lines) > 1 and lines[1]:
            children = lines[1].split(",")
        else:
            children = []
        self.order.append(node_value)
        return children

    def concat_order(self):
        # TODO: return joined string of self.order
        return "".join(self.order)


class WebSearcher(GraphSearcher):
    def __init__(self, driver):
        super().__init__()
        self.driver = driver
        self.tables = []

    def visit_and_get_children(self, node):
        # TODO: record node in self.order
        self.order.append(node)

        # TODO: fetch the page, parse HTML table into pandas, store it
        self.driver.get(node)
        html_tables = pd.read_html(StringIO(self.driver.page_source))
        if html_tables:
            self.tables.append(html_tables[0])
        children = []
        links = self.driver.find_elements(By.TAG_NAME, "a")
        for link in links:
            child_url = link.get_attribute("href")
            if child_url:
                children.append(child_url)

        # TODO: return list of links (<a> tags)
        return children

    def table(self):
        # TODO: return combined DataFrame
        return pd.concat(self.tables, ignore_index=True)


def get_password(travellog):
    """
    Given a DataFrame-like object with a 'clue' column,
    combine values into a password string.
    """
    # TODO: build string from travellog['clue']
    pass


def reveal_secrets(driver, url, travellog):
    """
    Automate secret-revealing:
    1. Generate clue/password
    2. Enter password into webpage
    3. Click buttons, wait for image
    4. Save image
    5. Return the location text
    """
    # TODO: implement using Selenium driver, retries, and requests
    password = "".join(str(val) for val in travellog["clue"])
    driver.get(url)
    for i in range(5):
        try:
            time.sleep(1)
            password_input = driver.find_element(By.ID, "password-textbox")
            break
        except Exception:
            time.sleep(1)
            continue
    password_input.send_keys(password)
    go_button = driver.find_element(By.ID, "submit-button")
    go_button.click()
    time.sleep(2)
    view_btn = driver.find_element(By.ID, "location-button")
    view_btn.click()
    time.sleep(2)
    img_element = driver.find_element(By.ID, "image")
    img_url = img_element.get_attribute("src")
    response = requests.get(img_url)
    with open("Current_Location.jpg", "wb") as f:
        f.write(response.content)
    current_location = driver.find_element(By.ID, "location").text
    return current_location