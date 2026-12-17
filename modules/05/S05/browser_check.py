from playwright.sync_api import sync_playwright
from pathlib import Path
import os
root=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME','/usr/bin/chromium'))
 p=b.new_page(); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto((root/'Skill05-Pilot.html').as_uri())
 def check(name,ok):
  assert ok,name
  print('PASS',name)
 def report():return p.locator('#report').inner_text()
 check('空白开始','研究问题待补' in report())
 for i,name in [(2,'Commute'),(1,'Fiber')]:
  p.evaluate(f'loadCase({i})')
  check(name,'达到登记目标' in report())
  with p.expect_download() as d:p.click('.primary')
  path=root/'examples'/(name+'.txt');d.value.save_as(path)
  check(name+' export','虚构教学示例' in path.read_text())
 check('保留首轮与复测','8/10' in report() and '10/10' in report() and '7/10' in report())
 check('无自动签字','尚未决定' in report())
 for width in (390,1280):
  p.set_viewport_size(dict(width=width,height=800))
  check('无横向溢出'+str(width),p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
 p.select_option('#mode',index=3)
 check('真实资料待核','暂停涉及' in report())
 p.select_option('#gate',index=2)
 check('无索引','暂停涉及' in report())
 p.fill('#ref','DOC');p.select_option('#gate',index=1)
 check('冲突','暂停涉及' in report())
 def fill(k,v):p.locator('[data-k='+k+']').first.fill(v)
 for n,x,t,w in [('0','0','90','分母为零'),('1','2','90','计数无效'),('10','-1','90','计数无效'),('10','1.5','90','计数无效'),('','2','90','分子或分母缺失'),('10','9','90','达到登记目标'),('3','2','66.6667','低于登记目标'),('10','9','101','目标待核'),('10','0','90','低于登记目标')]:
  fill('n',n);fill('x',x);fill('target',t)
  check(str((n,x,t)),w in p.locator('output').first.inner_text().split('复测')[0])
 p.locator('[data-k=timing]').first.select_option(index=2)
 check('事后判据','仅描述' in report())
 fill('owner','');check('复测缺责任','整改链待补' in report())
 p.fill('#question','<i>TEST</i>');check('按纯文本显示','<i>TEST</i>' in report())
 p.click('text=增加一个核查环节');check('增项',p.locator('article').count()==3)
 check('无页面异常',not errors)
 b.close()
