"""Calculator form templates. Calculations run in the browser only."""

import re
from html import escape as E


def number(i, label, default="", minv=0, maxv=None, step="any"):
    return (
        f'<label>{E(label)}<input id="{i}" type="number" min="{minv}"'
        + (f' max="{maxv}"' if maxv is not None else "")
        + f' step="{step}" value="{default}" required inputmode="decimal"></label>'
    )


def compensation(body):
    return (
        """<h1>经济补偿计算器</h1><p class="lede">按一般情形估算税前补偿。数据仅在浏览器内计算。</p><form id="comp-form" class="calc-panel" autocomplete="off"><div class="fields">"""
        + number("years", "完整工龄（年）", "", 0, 60, 1)
        + number("months", "剩余工龄（月）", "0", 0, 11, 1)
        + number("wage", "解除前12个月平均应得工资（元）", "", 0)
        + number("social", "当地上年度职工月平均工资（元）", "", 1)
        + number("minimum", "当地月最低工资（元，确认后填写）", "", 0)
        + number("last", "上月工资（元，计算代通知金用）", "0")
        + """<label>解除情形<select id="mode"><option value="n">假设依法应支付 N</option><option value="notice">第40条适用且未提前30日书面通知</option><option value="illegal">假设违法解除且选择赔偿金 2N</option><option value="none">普通个人辞职（通常无）</option></select></label>"""
        + number("extra", "另行协商的额外补偿（元）", "0")
        + """</div><p class="muted">额外补偿单列。个税请在下方另算。</p><button class="primary" type="submit">计算补偿</button><button class="secondary" type="reset">清空</button></form><section id="comp-result" class="result" aria-live="polite" hidden></section><h2 id="tax-calculator">一次性解除补偿个税计算器</h2><p class="lede">只填已确认符合规定的补偿和当地税务机关公布的免税额。工资、奖金、代通知金和股权等须另行核实。</p><form id="tax-form" class="calc-panel" autocomplete="off"><div class="fields">"""
        + number("taxcomp", "符合规定的一次性解除补偿（元）", "", 0)
        + number("taxlimit", "当地当期个税免税额度（元）", "", 1)
        + """</div><p class="muted">仅对超额部分按年度税率单独计税，未考虑其他扣除和结算款项。</p><button class="primary" type="submit">估算个税</button><button class="secondary" type="reset">清空</button></form><section id="tax-result" class="result" aria-live="polite" hidden></section><div class="prose"><h2 id="calculation">补偿计算说明</h2>"""
        + re.sub(r"^<h1>.*?</h1>\s*", "", body, count=1, flags=re.DOTALL)
        + """</div><script src="../_site/calc.js" defer></script>"""
    )


def cashflow():
    return (
        """<h1>离职现金流计算器</h1><p class="lede">逐月查看余额和首个资金缺口。输入不上传、不保存、不写入网址。</p><form id="cash-form" class="calc-panel" autocomplete="off"><div class="fields">"""
        + number("cash", "可动用现金（元）", "")
        + number("comp", "未计入现金的已到账补偿（元）", "0")
        + number("living", "每月生活及固定费用（含利息，元）", "", 1)
        + number("income", "每月确定净收入（元）", "0")
        + number("annual", "年度额外费用（保险等，元）", "0")
        + number("annualmonth", "年度费用首次支付月份", "12", 1, 12, 1)
        + number("debt", "到期本金及一次性支出（元）", "0")
        + number("debtmonth", "到期支付月份", "1", 1, 120, 1)
        + number("reserve", "独立应急储备（元）", "0")
        + number("benefit", "每月已确认失业金（元）", "0")
        + number("duration", "剩余领取月数", "0", 0, 120, 1)
        + number("horizon", "模拟月数", "36", 1, 120, 1)
        + """</div><p class="muted">按月末余额估算，不计投资收益或未到账补偿。月内收支顺序需另查。多笔债务分月到期时，请用<a href="../templates/cashflow.html">逐月预算表</a>。</p><button class="primary" type="submit">计算现金流</button><button class="secondary" type="reset">清空</button></form><section id="cash-result" class="result" aria-live="polite" hidden></section><p><a href="../templates/cashflow.html">逐月预算模板</a> · <a href="../docs/07-cashflow.html">现金流章节</a></p><script src="../_site/calc.js" defer></script>"""
    )
