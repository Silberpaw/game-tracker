from app.services.screenshot_ocr import amount, suggestions

def test_amount():
    assert amount('4.8328B') == 4832800000
    assert amount('43.227K') == 43227
    assert amount('118,211,609') == 118211609
    assert amount('1.2T') == 1200000000000

def test_distinct_metrics():
    r=suggestions('Total Attributes 4.8328B\nKnight Power 118.21M\nTotal Talents 43.227K')
    assert r['fields']=={'total_attributes':'4832800000','knight_power':'118210000','total_talents':'43227'}

def test_ranking_not_guessed():
    assert suggestions('Knight Ranking\nTotal Attributes 4.8B')['fields']=={}

def test_ambiguous():
    assert 'state_power' not in suggestions('State Power 1B\nState Power 2B')['fields']

def test_public_profile_labels():
    assert suggestions('Lv.500 Overall Attributes: 1.9386B')['fields'] == {'level':'500','total_attributes':'1938600000'}

def test_name_fallback():
    from app.services.screenshot_ocr import knight_name
    assert knight_name('Wee 1', 'ont $<i7—, Belisarius Wee') == 'Belisarius'
    assert knight_name('', 'Belisarius Antony') is None
    assert knight_name('Unknown Knight', '') == 'Unknown Knight'
