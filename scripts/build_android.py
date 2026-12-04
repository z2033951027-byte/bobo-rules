"""Build the ordered DoggyGo Android text providers from the repository's pinned data."""
from ipaddress import collapse_addresses, ip_network
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parent.parent
# Explicit mobile domains used by mainland apps, including names absent from older geo snapshots.
MOBILE_CN = """
qq.com weixin.com wechat.com wechatpay.com weixinbridge.com tenpay.com gtimg.com qpic.cn qlogo.cn
chaoxing.com chaoxing.cc chaoxingv.com xuexitong.com xuexi365.com xuexi365.net cldisk.com
cxbiji.com 5read.com superlib.com superlib.net sslibrary.com xxtmail.com ssreader.com.cn ssvideo.cn
taobao.com tmall.com tbcdn.cn alicdn.com alipay.com alipayobjects.com jd.com 360buyimg.com
meituan.com meituan.net dianping.com ele.me yangkeduo.com pinduoduo.com douyin.com douyinvod.com
douyinpic.com snssdk.com bilibili.com bilivideo.com hdslb.com biliapi.net xiaohongshu.com
xhscdn.com xhslink.com weibo.com weibo.cn sinaimg.cn baidu.com bdstatic.com amap.com autonavi.com
163.com 126.net zhihu.com zhimg.com cn local lan home.arpa localhost
""".split()
# International domains that should still use the node if local DNS gives a misleading address.
OVERSEAS = """
whatsapp.com whatsapp.net signal.org discord.com discord.gg reddit.com redd.it redditstatic.com
wikipedia.org wikimedia.org netflix.com nflxvideo.net spotify.com scdn.co bitbucket.org gitlab.com
vimeo.com vimeocdn.com dropbox.com dropboxusercontent.com proton.me protonmail.com duckduckgo.com
medium.com notion.so notion.site bbc.co.uk bbc.com archive.org openstreetmap.org
oaistatsig.com openaimerge.com workoscdn.com labs.google colab.google colab.dev cloudshell.dev
ggpht.com youtu.be youtube-nocookie.com youtubekids.com gmail.com googlemail.com
""".split()
OVERSEAS_EXACT = ['challenges.cloudflare.com', 'workos.imgix.net']
LOCAL_NAMES = ['localhost', 'router', 'printer', 'nas', 'gateway']


def names(kind, values):
    return [f'{kind},{value}' for value in dict.fromkeys(x.removeprefix('.') for x in values)]


def build(source, destination):
    root_rule, = source['rules']
    local, routes = root_rule['rules']
    preferred, geography = routes['rules']
    assert source['version'] == 1 and root_rule['mode'] == 'and'
    assert local['invert'] and geography['invert'] and routes['mode'] == 'or'
    reserved, direct_names, direct_suffixes, lan = local['rules']
    china, ranges = geography['rules']
    assert len(china['domain_suffix']) > 4000 and len(ranges['ip_cidr']) > 4000
    priority = names('DOMAIN-SUFFIX', sorted(set(x.lstrip('.') for x in preferred['domain_suffix']) | set(OVERSEAS)))
    priority += names('DOMAIN', OVERSEAS_EXACT)
    domestic = names('DOMAIN-SUFFIX', MOBILE_CN + direct_suffixes['domain_suffix'] + lan['domain_suffix'] + china['domain_suffix'])
    domestic += names('DOMAIN', LOCAL_NAMES + direct_names['domain'] + china['domain'])
    networks = [ip_network(cidr) for cidr in reserved['ip_cidr'] + ranges['ip_cidr']]
    for family in (4, 6):
        domestic += [f'IP-CIDR,{network}' for network in collapse_addresses(n for n in networks if n.version == family)]
    # The dot matches dotted hostnames even if DNS has no answer. Both address families cover IP-only traffic.
    fallback = ['DOMAIN-KEYWORD,.', 'IP-CIDR,0.0.0.0/0', 'IP-CIDR,::/0']
    # A remote subscription has a single policy. With a DIRECT default, P or (not D and F)
    # exactly reproduces the ordered PROXY / DIRECT / PROXY decisions of the three providers.
    def logical(operator, clauses):
        return operator + ',(' + ','.join('(' + rule + ')' for rule in clauses) + ')'

    direct_match = logical('OR', dict.fromkeys(domestic))
    fallback_match = logical('OR', fallback)
    proxy_remainder = logical('AND', [logical('NOT', [direct_match]), fallback_match])
    single = priority + [proxy_remainder]
    for filename, rows in [('bobo-overseas-priority.list', priority), ('bobo-cn-direct.list', domestic),
                           ('bobo-proxy-fallback.list', fallback), ('bobo-one.list', single)]:
        (destination / filename).write_text('\n'.join(dict.fromkeys(rows)) + '\n', encoding='utf-8')


if __name__ == '__main__':
    build(json.loads((ROOT / 'bobo-final-proxy.json').read_text(encoding='utf-8')), ROOT)
