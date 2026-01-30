from django.contrib import auth
from .models import Ouser
from django.contrib.auth import authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
# 第四个是 auth中用户权限有关的类。auth可以设置每个用户的权限。
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, redirect
from django.http import HttpResponseRedirect
from .forms import UserForm, LoginForm, ProfileForm
import re


# 注册
@csrf_exempt
def register_view(request):
    context = {}
    if request.method == 'POST':
        form = UserForm(request.POST)
        next_to = request.POST.get('next', '')
        if form.is_valid():
            # 获得表单数据
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            password2 = form.cleaned_data['password2']
            email = form.cleaned_data['email']
            context = {'username': username, 'pwd': password, 'email': email}
            if password.isdigit():
                context['pwd_error'] = 'nums'
                return render(request, 'account/signup.html', context)
            if password != password2:
                context['pwd_error'] = 'unequal'
                return render(request, 'account/signup.html', context)

            # 判断用户是否存在
            user = Ouser.objects.filter(username=username)
            Email = Ouser.objects.filter(email=email)
            pwd_length = len(password)
            if pwd_length < 4 or pwd_length > 20:
                context['pwd_error'] = 'length'
                return render(request, 'account/signup.html', context)

            user_length = len(username)

            if user_length < 3 or user_length > 20:
                context['user_error'] = 'length'
                return render(request, 'account/signup.html', context)
            if user:
                context['user_error'] = 'exit'
                return render(request, 'account/signup.html', context)
            if not re.match(r'^[a-zA-Z0-9_.-]+@[a-zA-Z0-9-]+(\.[a-zA-Z0-9-]+)*\.[a-zA-Z0-9]{2,6}$', email):
                context['email_error'] = 'format'
                return render(request, 'account/signup.html', context)
            if Email:
                context['email_error'] = 'exit'
                return render(request, 'account/signup.html', context)
            # 添加到数据库（还可以加一些字段的处理）
            user = Ouser.objects.create_user(username=username, password=password, email=email)
            user.save()
            user = auth.authenticate(username=username, password=password)

            # 添加到session
            request.session['username'] = username
            request.session['uid'] = user.id  # type: ignore[attr-defined]
            request.session['nick'] = ''

            # 调用auth登录
            auth.login(request, user)
            # 重定向到首页
            if not next_to:
                next_to = '/'
            return redirect(next_to)
    else:
        next_to = request.GET.get('next', '/')
        context = {'isLogin': False}
        context['next_to'] = next_to
    # 将req 、页面 、以及context{}（要传入html文件中的内容包含在字典里）返回
    return render(request, 'account/signup.html', context)


# 登陆
@csrf_exempt
def login_view(request):
    context = {}
    if request.method == 'POST':
        form = LoginForm(request.POST)
        next_to = request.POST.get('next', '/')

        remember = request.POST.get('remember', 0)
        if form.is_valid():
            # 获取表单用户密码
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            context = {'username': username, 'pwd': password}
            # 获取的表单数据与数据库进行比较
            user = authenticate(username=username, password=password)
            if next_to == '':
                next_to = '/'
            if user:
                if user.is_active:
                    # 比较成功，跳转index
                    auth.login(request, user)
                    request.session['username'] = username
                    request.session['uid'] = user.id  # type: ignore[attr-defined]
                    request.session['nick'] = None
                    request.session['tid'] = None
                    response = HttpResponseRedirect(next_to)
                    if remember != 0:
                        response.set_cookie('username', username)
                    else:
                        response.set_cookie('username', '', max_age=-1)
                    return response
                else:
                    context['inactive'] = True
                    return render(request, 'account/login.html', context)
            else:
                # 比较失败，还在login
                context['error'] = True
                return render(request, 'account/login.html', context)
    else:
        next_to = request.GET.get('next', '/')

        context['next_to'] = next_to

    return render(request, 'account/login.html', context)


# 登出
def logout_view(request):
    # 清理cookie里保存username
    next_to = request.GET.get('next', '/')
    if next_to == '':
        next_to = '/'
    auth.logout(request)
    return redirect(next_to)


@login_required
def profile_view(request):
    return render(request, 'oauth/profile.html')


@login_required
@csrf_exempt
def change_profile_view(request):
    if request.method == 'POST':
        # 上传文件需要使用request.FILES
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            # 添加一条信息,表单验证成功就重定向到个人信息页面
            messages.add_message(request, messages.SUCCESS, '个人信息更新成功！')
            return redirect('accounts:profile')
    else:
        # 不是POST请求就返回空表单
        form = ProfileForm(instance=request.user)
    return render(request, 'oauth/change_profile.html', context={'form': form})



@login_required
def user_profile_view(request, username):
    from django.shortcuts import get_object_or_404
    user = get_object_or_404(Ouser, username=username)
    return render(request, 'oauth/profile.html', {'user': user})


# 密码重置请求
@csrf_exempt
def password_reset_request_view(request):
    context = {}
    if request.method == 'POST':
        from django.core.mail import send_mail
        from django.conf import settings

        username = request.POST.get('username', '')
        email = request.POST.get('email', '')
        contact = request.POST.get('contact', '')
        reason = request.POST.get('reason', '')

        context = {
            'username': username,
            'email': email,
            'contact': contact,
            'reason': reason
        }

        # 验证必填字段
        if not username or not email:
            context['message'] = '请填写用户名和注册邮箱'
            return render(request, 'account/password_reset_request.html', context)

        # 构建邮件内容
        subject = '申请重置软件'
        message = f"""
用户名: {username}
注册邮箱: {email}
联系方式: {contact if contact else '未提供'}
备注说明: {reason if reason else '无'}

请留下联系方式，以便管理员与用户联系处理密码重置请求。
"""
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = ['leyou@qq.com']

        try:
            send_mail(
                subject,
                message,
                from_email,
                recipient_list,
                fail_silently=False
            )
            context['message'] = '申请已提交，我们将尽快与您联系！'
        except Exception as e:
            context['message'] = f'提交失败，请稍后重试。错误信息：{str(e)}'

    return render(request, 'account/password_reset_request.html', context)
