'''
Important!
Enter your full name (as it appears on Canvas) and NetID.  
If you are working in a group (maximum of 3 members), include the full names and NetIDs of all your partners.  
If you're working alone, enter `None` for the partner fields.
'''

'''
Project: MP5
Student 1: Chenru Wang, cwang975
Student 2: None, None
Student 3: None, None
'''

# Add additional imports if needed
import io
import re
import time
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from flask import Flask, jsonify, make_response, request, Response

# Add implementation here

# TODO: Add a comment about your data source
# Source of data:
# URL: https://www.kaggle.com/datasets/sadiajavedd/students-academic-performance-dataset
# Description: This dataset contains academic performance metrics (math, reading, writing scores) 
# along with demographic features for 1,000 students.
# TODO: Add a comment about your data source

def pre_save_dashboard_plots():
    # 1. Save standard dashboard1.svg (default bins=20)
    fig1, ax1 = plt.subplots()
    ax1.hist(df['math score'], bins=20, color='skyblue', edgecolor='black')
    ax1.set_xlabel('Math Score')
    ax1.set_ylabel('Number of Students')
    ax1.set_title('Distribution of Math Scores (bins=20)')
    fig1.savefig('dashboard1.svg', format='svg')
    plt.close(fig1)

    # 2. Save dashboard1-query.svg (explicit bins=100 as per instructions)
    fig2, ax2 = plt.subplots()
    ax2.hist(df['math score'], bins=100, color='skyblue', edgecolor='black')
    ax2.set_xlabel('Math Score')
    ax2.set_ylabel('Number of Students')
    ax2.set_title('Distribution of Math Scores (bins=100)')
    fig2.savefig('dashboard1-query.svg', format='svg')
    plt.close(fig2)

    # 3. Save dashboard2.svg (completely distinct chart type - boxplot)
    fig3, ax3 = plt.subplots()
    female_scores = df[df['gender'] == 'female']['reading score']
    male_scores = df[df['gender'] == 'male']['reading score']
    ax3.boxplot([female_scores, male_scores], labels=['Female', 'Male'])
    ax3.set_xlabel('Gender')
    ax3.set_ylabel('Reading Score')
    ax3.set_title('Reading Score Distribution by Gender')
    fig3.savefig('dashboard2.svg', format='svg')
    plt.close(fig3)
    
    
app = Flask(__name__)
df = pd.read_csv("main.csv")
pre_save_dashboard_plots()
browse_json_log = {} 
visitors_list = []
visit_count = 0 
click_A = 0 
click_B = 0 
best_version = None

@app.route('/')
def home(): 
    global visit_count, click_A, click_B, best_version 
    visit_count += 1 
    if visit_count <= 10: 
        if visit_count % 2 == 1: 
            version = "A" 
        else: 
            version = "B" 
    else: 
        if best_version is None: 
            if click_B > click_A: 
                best_version = "B" 
            else: 
                best_version = "A" 
        version = best_version 
        
    if version == "A": 
        donate_url = "/donate.html?from=A" 
        link_color = "blue" 
    else: 
        donate_url = "/donate.html?from=B" 
        link_color = "red" 
        
    with open("index.html") as f: 
        html = f.read() 
    rendered_html = html.replace("{{ donate_url }}", donate_url).replace("{{ link_color }}", link_color) 
    return rendered_html

@app.route('/dashboard1.svg')
def dashboard1(): 
    bins_val = request.args.get('bins', default=20, type=int) 
    fig, ax = plt.subplots() 
    ax.hist(df['math score'], bins=bins_val, color='skyblue', edgecolor='black') 
    ax.set_xlabel('Math Score') 
    ax.set_ylabel('Number of Students') 
    ax.set_title(f'Distribution of Math Scores (bins={bins_val})') 
    
    f = io.StringIO() 
    fig.savefig(f, format='svg') 
    plt.close(fig) 
    
    # Send purely clean Content-Type headers without any charset trailing junk
    res = Response(f.getvalue(), mimetype='image/svg+xml') 
    res.headers["Content-Type"] = "image/svg+xml" 
    return res

@app.route('/dashboard2.svg')
def dashboard2(): 
    fig, ax = plt.subplots() 
    female_scores = df[df['gender'] == 'female']['reading score'] 
    male_scores = df[df['gender'] == 'male']['reading score'] 
    ax.boxplot([female_scores, male_scores], labels=['Female', 'Male']) 
    ax.set_xlabel('Gender') 
    ax.set_ylabel('Reading Score') 
    ax.set_title('Reading Score Distribution by Gender') 
    
    f = io.StringIO() 
    fig.savefig(f, format='svg') 
    plt.close(fig) 
    
    res = Response(f.getvalue(), mimetype='image/svg+xml') 
    res.headers["Content-Type"] = "image/svg+xml" 
    return res

@app.route('/browse.html')
def browse(): 
    # Hint2 
    pd.set_option('display.max_colwidth', None) 
    # turn dataframe to html 
    table_html = df.to_html(index=False) 
    # Hint1 
    html_content = f"""
    <html> 
    <body> 
    <h1>Browse Student Performance Data</h1> 
    <p><a href="/">Back to Home</a></p> 
    {table_html} 
    </body> 
    </html> 
    """ 
    return html_content

@app.route('/browse.json')
def browse_json(): 
    global browse_json_log, visitors_list 
    client_ip = request.remote_addr 
    current_time = time.time() 
    if client_ip in browse_json_log: 
        last_visit_time = browse_json_log[client_ip] 
        time_elapsed = current_time - last_visit_time 
        if time_elapsed < 60: 
            retry_after_seconds = int(60 - time_elapsed) 
            response = Response("Too Many Requests. Please wait.", status=429) 
            response.headers["Retry-After"] = str(retry_after_seconds) 
            return response 
    browse_json_log[client_ip] = current_time 
    visitors_list.append(client_ip) 
    return jsonify(df.to_dict(orient="records"))

@app.route('/visitors.json')
def visitors_json(): 
    return jsonify(visitors_list)

@app.route('/donate.html')
def donate(): 
    global click_A, click_B 
    
    from_version = request.args.get("from") 
    
    if from_version == "A": 
        click_A += 1 
    elif from_version == "B": 
        click_B += 1 
    html_content = """ 
    <html> 
    <body> 
    <h1>Support Our Data Project</h1> 
    <p>Maintaining the infrastructure to analyze student academic performance records requires hosting costs.</p> 
    <p>Your generous donation helps us keep this dashboard free and open-source.</p> 
    <p><a href="/">Back to Home</a></p> 
    </body> 
    </html> 
    """ 
    return html_content

@app.route('/email', methods=["POST"])
def email(): 
    email = str(request.data, "utf-8") 
    if len(re.findall(r"^[a-zA-Z0-9]+@[a-zA-Z0-9]+\.[a-zA-Z]{3}$", email)) > 0: 
        # # 1 
        with open("emails.txt", "a") as f: 
            # open file in append mode 
            f.write(email + "\n") 
        # # 2 
        with open("emails.txt", "r") as f: 
            num_subscribed = len(f.readlines()) 
        return jsonify(f"thanks, your subscriber number is {num_subscribed}!") 
    return jsonify("Stop being so careless! Please enter a valid email address.")

if __name__ == '__main__': 
    app.run(host="0.0.0.0", debug=True, threaded=False) # don't change this line!
    
# NOTE: app.run never returns (it runs for ever, unless you kill the process)
# Thus, don't define any functions after the app.run call, because it will
# never get that far.
