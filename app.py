from flask import Flask,request,redirect,url_for,render_template,make_response
from datetime import datetime
app=Flask(__name__)
userdata={}#used to store userdata
statements={}#used to store statements data
@app.route('/')
def index():
    return render_template('welcome.html')
@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        username=request.form['username']#gets the client username by form method
        useremail=request.form['useremail']
        userpassword=request.form['userpassword']
        userpin_no=request.form['userpin_no']
        if username not in userdata:
            userdata[username]={'Useremail':useremail,'UserPassword':userpassword,'UserPin_no':userpin_no,'Amount':0}

            if username not in statements:
                statements[username]={'deposit_sts':[],'withdraw_sts':[]}
            return redirect(url_for('login'))
        else:
            return 'Username already Existed'
        
    return render_template('register.html')

@app.route('/login',methods=['GET','POST'])
def login():

    if request.method=='POST':
        login_username=request.form['username']#gets the client username by form method
        
        login_password=request.form['userpassword']
        login_userpinno=request.form['userpin_no']
        if login_username in userdata:#checks the login username exists in userdata
            stored_password=userdata[login_username]['UserPassword']
            if login_password==stored_password:
                stored_pinno=userdata[login_username]['UserPin_no']
                if stored_pinno==login_userpinno:
                        
                        #creating a cookie for user identification temporary info about user
                        resp=make_response(redirect(url_for('dashboard')))
                        resp.set_cookie('UserId',login_username)
                        return resp
                else:
                    return 'user pinno was wrong'
            else:
                return 'userpassword was wrong'
        else:
            return 'Username was wrong'
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if request.cookies.get('UserId'):
        return render_template('dashboard.html')
    else:
        return 'pls login to access dashboard'
    

@app.route('/Deposit',methods=['GET','POST'])
def Deposit():
    if request.cookies.get('UserId'):
        username=request.cookies.get('UserId')
        if request.method=="POST":
            Deposit_amount=int(request.form['Deposit_Amount'])
            balance_amount=userdata[username]['Amount']
            if Deposit_amount>0:
                if Deposit_amount%100==0:
                    if Deposit_amount<=50000:
                        userdata[username]['Amount']=balance_amount+Deposit_amount
                        deposit_time=datetime.now()#generate current time
                        deposit_data=(Deposit_amount,deposit_time)
                        statements[username]['deposit_sts'].append(deposit_data)
                        return redirect(url_for('userbalance'))
                    else:
                        return 'Amount should be <=50000'
                else:
                    return 'Amount should be multiple of 100'
            else:
                return 'Amount should be greater than 0'
            
        return render_template('deposit.html')
    else:
        return 'pls login to access dashboard features'
    

@app.route('/Withdraw',methods=['GET','POST'])
def Withdraw():
    if request.cookies.get('UserId'):
        username=request.cookies.get('UserId')
        if request.method=="POST":
            withdraw_amount=int(request.form['withDraw_Amount'])
            balance_amount=userdata[username]['Amount']
            if withdraw_amount>0:
                if withdraw_amount%100==0:
                    if withdraw_amount<=balance_amount:
                        userdata[username]['Amount']=balance_amount-withdraw_amount
                        withdraw_time=datetime.now()#generate current time
                        withdraw_data=(withdraw_amount,withdraw_time)
                        statements[username]['withdraw_sts'].append(withdraw_data)
                        return redirect(url_for('userbalance'))
                    else:
                        return 'Amount is insufficient'
                else:
                    return 'Amount should be multiple of 100'
            else:
                return 'Amount should be greater than 0'
            
        return render_template('withdraw.html') 
    else:
        return 'pls login to access dashboard features'       

@app.route('/userstatements')
def userstatements():
    if request.cookies.get('UserId'):
        username=request.cookies.get('UserId')
        user_depositstatements=statements[username]['deposit_sts']#returns list of deposit_sts
        user_withdrawstatements=statements[username]['withdraw_sts']#returns list of withdraw_sts

        return render_template('statements.html',
                           user_depositstatements=user_depositstatements,
                           user_withdrawstatements=user_withdrawstatements)
    else:
    
        return 'pls login to access dashboard features' 
    
@app.route('/userbalance')
def userbalance():
    if request.cookies.get('UserId'):
        username=request.cookies.get('UserId')
        user_balanceamount=userdata[username]['Amount']
        return render_template('balance.html',user_balanceamount=user_balanceamount)
    else:
        return 'pls login to access dashboard features'
    
@app.route('/logout')
def logout():
    if request.cookies.get('UserId'):
        resp=make_response(redirect(url_for('login')))
        resp.delete_cookie('UserId')
        return resp
    else:
        return 'pls login to logout'
app.run(use_reloader=True,debug=True)