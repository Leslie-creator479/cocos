"""지문 문장마다 읽어 주는 MP3를 만들어 index.html의 SAUDIO 블록에 넣는다.
사용법: python3 build_saudio.py 경로/index.html [...]
준비물: build_audio.py와 같음 (kokoro-onnx, soundfile, ffmpeg, /home/claude/.kokoro 모델)
- 목소리는 단어 발음과 같은 af_heart, 원래 속도(1.0)로 녹음하고, 0.8배는 페이지에서 재생 속도로 조절한다.
- SAUDIO 블록이 없으면 AUDIO:END 바로 뒤에 새로 만든다.
"""
import base64, os, re, subprocess, sys, tempfile, html
from build_audio import ensure_models, VOICE

SPEED = 1.0
# 잘못 읽는 고유명사 등: 단어 -> 올바른 발음기호(Kokoro/misaki 표기)
PRON = {'Prabhu': 'pɹˈɑːbuː', 'Trisha': 'tɹˈɪʃə', 'qwerty': 'kwˈɜːɹɾi', 'analyses': 'ɐnˈæləsˌiːz', 'extracts': 'ɪkstɹˈækts', 'Goethe': 'ɡˈɜːɹtə', "Goethe's": 'ɡˈɜːɹtəz', 'Guernica': 'ɡwˈɛɹnɪkə', 'Juvisy': 'ʒˌuːviːzˈiː',
        'Montigny-le-Roi': 'mˌɔntiːnjˈiː ləɹwˈɑː', 'Verrier': 'vˌɛɹiˈeɪ', 'Urbain': 'ʊɹbˈæn',
        'Flammarion': 'flˌæməɹiˈɔːn', 'Concord': 'kˈɑːŋkɚd', 'Caltech': 'kˈælˌtɛk', 'Jacques': 'ʒˈɑːk',
        'Göttingen': 'ɡˈɜːtɪŋən', 'satisficing': 'sˈæɾɪsfˌaɪsɪŋ', 'MacCarthy': 'məkˈɑːɹθi', 'Wohlleben': 'vˈoʊleɪbən',
        'Joshua': 'dʒˈɑːʃuə', 'enset': 'ˈɛnsɛt', 'Enset': 'ˈɛnsɛt',
        'Klara': 'klˈɑːɹə', "Klara's": 'klˈɑːɹəz', 'Kazuo': 'kˈɑːzuːoʊ', 'Ishiguro': 'ˌɪʃɪɡˈʊɹoʊ', 'Yongdalsa': 'jˈɔŋdɑːlsɑː'}
PRON['taekbae'] = 'tˈɛkbˌɛ'; PRON['Taekbae'] = 'tˈɛkbˌɛ'  # 택배(ce2kim 2과)
PRON.update({'Hwang': 'hwˈɑːŋ', "Hwang's": 'hwˈɑːŋz', 'Yun-seok': 'jˈuːnsˌʌk', 'gwageo': 'ɡwˈɑːɡʌ', 'naengmyeon': 'nˈɛŋmjʌn', 'jeonin': 'dʒˈʌnɪn', 'Joseon': 'dʒˈoʊsʌn'})  # 황윤석·과거·냉면·전인·조선(ce2kim 2과 2번)
PRON.update({'Seyfarth': 'sˈaɪfɑːɹθ', 'Braque': 'bɹˈɑːk', 'Gris': 'ɡɹˈiːs', 'mopane': 'moʊpˈɑːni', 'esports': 'ˈiːspɔːɹts', 'terracentric': 'tˌɛɹəsˈɛntɹɪk', 'biomass': 'bˈaɪoʊmæs', 'preloaded': 'pɹˌiːlˈoʊdᵻd', 'fresh produce': 'fɹˈɛʃ pɹˈɑːduːs', 'line lives on': 'lˈaɪn lˈɪvz ˈɔn'})  # 2027학년도 수능(suneung-2026-11)
PRON.update({'Virchow': 'fˈɪɹkoʊ', 'record students': 'ɹᵻkˈɔːɹd stˈuːdənts', 'how we live': 'hˌaʊ wiː lˈɪv'})  # 2021 6월 고1(2021-06-g1)
PRON.update({'never read?': 'nˈɛvɚ ɹˈɛd?', 'increase their effective': 'ɪnkɹˈiːs ðɛɹ ɪfˈɛktɪv'})  # 2021년 3월 고1(24·34번)
PRON.update({'Zeigarnik': 'zaɪɡˈɑːɹnɪk', 'Mazur': 'məzˈʊɹ', 'sign that read': 'sˈaɪn ðæt ɹˈɛd'})  # 2021 9월 고1(2021-09-g1)
PRON.update({'experts estimate': 'ˈɛkspɜːts ˈɛstᵻmˌeɪt', 'people use and': 'pˈiːpəl jˈuːz ænd', 'actually use': 'ˈæktʃuːəli jˈuːz', 'babies construct': 'bˈeɪbiz kənstɹˈʌkt', 'Eli Pariser': 'ˈiːlaɪ pˈæɹɪsɚ'})  # 2021 11월 고1(2021-11-g1)
PRON.update({'Diderot': 'dˈiːdəɹoʊ'})  # 2021 6월 고2(2021-06-g2) 31번
PRON.update({'inhabitants live together': 'ɪnhˈæbɪtənts lˈɪv təɡˈɛðɚ', 'Tchaikovsky': 'tʃaɪkˈɔːfski', 'Berlioz': 'bˈɛɹliˌoʊz', 'compound the stress': 'kəmpˈaʊnd ðə stɹˈɛs'})  # 2021 3월 고2(2021-03-g2)
PRON.update({'Inuit': 'ˈɪnjuːɪt', 'ethos': 'ˈiːθɑːs'})  # 2021 9월 고2(2021-09-g2) 36번
PRON.update({'Ariely': 'ˌɑːɹiˈɛli', 'uplift': 'ˈʌplɪft', 'Montesquieu': 'mˌɑːntəskjˈuː'})  # 2021 11월 고2(2021-11-g2)
PRON.update({'record everything': 'ɹᵻkˈɔːɹd ˈɛvɹɪθˌɪŋ', 'interrupt': 'ˌɪntɚɹˈʌpt'})  # 2020 3월 고1(2020-03-g1) 20·41-42번
PRON.update({'brain uses': 'bɹˈeɪn jˈuːzᵻz', 'muscles use even': 'mˈʌsəlz jˈuːz ˈiːvən', 'She read a lot': 'ʃiː ɹˈɛd ɐ lˈɑːt', 'items like produce': 'ˈaɪɾəmz lˈaɪk pɹˈoʊduːs', 'If produce': 'ɪf pɹˈoʊduːs', 'Undset': 'ˈʊnsɛt'})  # 2020 6월 고1(2020-06-g1)
PRON.update({'may no longer use': 'mˈeɪ nˌoʊ lˈɑːŋɡɚ jˈuːz', 'clubs use': 'klˈʌbz jˈuːz', 'cheaply use': 'tʃˈiːpli jˈuːz', 'currently use': 'kˈɜːɹəntli jˈuːz', 'decreased': 'dᵻkɹˈiːst', 'decreasing': 'dᵻkɹˈiːsɪŋ', 'Bordeaux': 'bɔːɹdˈoʊ', 'distributed': 'dɪstɹˈɪbjuːɾᵻd', 'a learned': 'ɐ lˈɜːnd', 'to conflict': 'tə kˈɑːnflɪkt', 'impacted': 'ɪmpˈæktᵻd', 'Reciprocity': 'ɹˌɛsᵻpɹˈɑːsᵻɾi', 'reciprocity': 'ɹˌɛsᵻpɹˈɑːsᵻɾi'})  # 2020 9월 고1(2020-09-g1)
PRON.update({'Saint Louis': 'sˈeɪnt lˈuːɪs', 'Medici': 'mˈɛdɪtʃi', 'shoe size increases': 'ʃˈuː sˈaɪz ɪnkɹˈiːsᵻz', 'also use other': 'ˈɔːlsoʊ jˈuːz ˈʌðɚ', 'zeitgeber': 'zˈaɪtɡˌeɪbɚ', 'in-group': 'ˈɪnɡɹˌuːp'})  # 2020 11월 고1(2020-11-g1)
PRON.update({'had to use': 'hædtə jˈuːz', 'Bridgend': 'bɹɪdʒˈɛnd', 'Dainin': 'dˈaɪnɪn', 'Katagiri': 'kˌɑːtɑːɡˈɪɹi', 'Christiaan': 'kɹˈɪstʃən', 'Huygens': 'hˈaɪɡənz', 'Byrne': 'bˈɜːn', 'Hediger': 'hˈɛdɪɡɚ'})  # 2020 3월 고2(2020-03-g2)
PRON.update({'plant uses': 'plˈænt jˈuːzᵻz', 'distributing': 'dɪstɹˈɪbjuːɾɪŋ', 'recency': 'ɹˈiːsənsi', 'Rokeach': 'ɹoʊkˈiːtʃ', 'Uluru': 'ˌuːləɹˈuː', 'Ayers': 'ˈɛɹz', 'combat it': 'kəmbˈæt ɪt'})  # 2020 6월 고2(2020-06-g2)
PRON.update({'turn lead into': 'tˈɜːn lˈɛd ˌɪntʊ', 'from lead to gold': 'fɹʌm lˈɛd tə ɡˈoʊld', 'many alternate paths': 'mˈɛni ˈɔːltɚnət pˈæθs', 'Noah': 'nˈoʊə', 'Harari': 'hɑːɹˈɑːɹi', 'Byrd': 'bˈɜːd', 'Granovetter': 'ɡɹˈænəvˌɛɾɚ', 'Christakis': 'kɹɪstˈɑːkɪs', 'sapiens': 'sˈeɪpiənz', 'Ariane': 'ˌɑːɹiˈæn', 'recreation of a similar': 'ɹˌiːkɹiːˈeɪʃən əvə sˈɪmɪlɚ'})  # 2020 11월 고2(2020-11-g2)
PRON.update({'Chisholm': 'tʃˈɪzəm', 'the close of the speech': 'ðə klˈoʊz ʌvðə spˈiːtʃ', 'Pavia': 'pəvˈiːə'})  # 2019 3월 고1(2019-03-g1)
PRON.update({'Bolívar': 'bəlˈiːvɑːɹ', 'Simón': 'siːmˈoʊn', 'Phoetus': 'fˈiːɾəs'})  # 2019 6월 고1(2019-06-g1) 26·36번
PRON.update({"D'Adamo": 'dəˈɑːdəmoʊ', 'learn and live': 'lˈɜːn ænd lˈɪv', 'will naturally increase': 'wɪl nˈætʃɚɹəli ɪŋkɹˈiːs'})  # 2019 11월 고1(2019-11-g1)
PRON.update({'striking mismatch': 'stɹˈaɪkɪŋ mˈɪsmætʃ', 'approaches the day impacts': 'ɐpɹˈoʊtʃᵻz ðə dˈeɪ ɪmpˈækts', 'not only impacts': 'nˌɑːt ˈoʊnli ɪmpˈækts', 'can shoot video, record': 'kæn ʃˈuːt vˈɪdɪoʊ, ɹᵻkˈɔːɹd', 'only increases': 'ˈoʊnli ɪŋkɹˈiːsᵻz', 'us live our': 'ˌʌs lˈɪv ˌaʊɚ', 'breathe and live on Earth': 'bɹˈiːð ænd lˈɪv ˌɔn ˈɜːθ', 'Cassatt': 'kəsˈæt', 'Degas': 'dᵻɡˈɑː'})  # 2019 9월 고1(2019-09-g1)
PRON.update({'show and increase the chances': 'ʃˈoʊ ænd ɪnkɹˈiːs ðə tʃˈænsᵻz', 'and insert': 'ænd ɪnsˈɜːt', 'doctors use to keep': 'dˈɑːktɚz jˈuːz tə kˈiːp', 'or separate them': 'ɔːɹ sˈɛpɚɹˌeɪt ðˌɛm', 'Schachter': 'ʃˈæktɚ', 'Sivers': 'sˈɪvɚz', 'Hakan': 'hˈɑːkɑːn', 'Ozcelik': 'ˈoʊztʃəlˌɪk', 'significantly decrease': 'sɪɡnˈɪfɪkəntli dᵻkɹˈiːs', 'kinesthetic': 'kˌɪnəsθˈɛɾɪk', 'transfers': 'tɹænsfˈɜːz', 'Bach': 'bˈɑːk', 'Chopin': 'ʃˈoʊpæn', 'Krejci': 'kɹˈeɪtʃi'})  # 2019 6월 고2(2019-06-g2)
PRON.update({'innate': 'ɪnˈeɪt', 'Jan': 'jˈɑːn', 'Kubelik': 'kˈuːbəlˌɪk', 'Hurok': 'hjˈʊɹɑːk', 'Mischa': 'mˈiːʃə'})  # 2019 3월 고2(2019-03-g2)
PRON.update({'Candide': 'kɑːndˈiːd', 'Amory': 'ˈeɪmɚɹi', 'Fermat': 'fɛɹmˈɑː', "Fermat's": 'fɛɹmˈɑːz', 'that use external': 'ðæt jˈuːz ɛkstˈɜːnəl', 'Many firms use': 'mˈɛni fˈɜːmz jˈuːz'})  # 2019 9월 고2(2019-09-g2)
PRON.update({'Madeleine uses': 'mˈædəlɪn jˈuːzᵻz', 'Alexandra uses': 'ˌælɪɡzˈændɹə jˈuːzᵻz', 'Laserstein': 'lˈɑːzɚʃtˌaɪn', 'Lotte': 'lˈɔːtə', 'Vaish': 'vˈeɪʃ', 'predetermination': 'pɹˌiːdɪtˌɜːmᵻnˈeɪʃən', 'anticipate, excuse': 'æntˈɪsᵻpˌeɪt, ɛkskjˈuːz', "can't recall it": 'kˈænt ɹᵻkˈɔːl ɪt', 'instantly recall': 'ˈɪnstəntli ɹᵻkˈɔːl'})  # 2019 11월 고2(2019-11-g2)
PRON.update({'Mae': 'mˈeɪ', 'Use it to your': 'jˈuːz ɪt tə jʊɹ', 'greatly increase your': 'ɡɹˈeɪtli ɪnkɹˈiːs jʊɹ', 'often use the back': 'ˈɔfən jˈuːz ðə bˈæk', 'use them often': 'jˈuːz ðˌɛm ˈɔfən', 'live happily ever': 'lˈɪv hˈæpɪli ˈɛvɚ', 'Storytellers present': 'stˈɔːɹitˌɛlɚz pɹɪzˈɛnt'})  # 2018 3월 고1(2018-03-g1)
PRON.update({'can impact': 'kæn ɪmpˈækt', 'issue present arguments': 'ˈɪʃuː pɹᵻzˈɛnt ˈɑːɹɡjuːmənts', 'advocates for': 'ˈædvəkəts fɔːɹ', 'heterogeneity': 'hˌɛɾɚɹoʊdʒənˈiːəɾi', 'Rutte': 'ɹˈʊtə', 'Rangan': 'ɹˈɑːŋɡən', "Rangan's": 'ɹˈɑːŋɡənz', 'Clara': 'klˈæɹə', 'doctorate': 'dˈɑːktəɹət'})  # 2018 11월 고1(2018-11-g1)
PRON.update({'Deng Xiaoping': 'dˈʌŋ ʃˌaʊpˈɪŋ', 'innately': 'ɪnˈeɪtli', 'actually decrease': 'ˈæktʃuːəli dᵻkɹˈiːs', 'record it as an audio note': 'ɹᵻkˈɔːɹd ɪɾ æz ɐn ˈɔːdɪˌoʊ nˈoʊt', 'overestimate': 'ˌoʊvɚɹˈɛstᵻmˌeɪt', 'trivets': 'tɹˈɪvɪts', 'occasionally conduct': 'əkˈeɪʒənəli kəndˈʌkt'})  # 2018 9월 고1(2018-09-g1)
PRON.update({'Rukh': 'ɹˈʊk', 'UNESCO': 'juːnˈɛskoʊ', "UNESCO's": 'juːnˈɛskoʊz', 'Pyramide': 'pˌɪɹəmˈiːd', 'Marc-Antoine': 'mˌɑːɹk ɑːntwˈɑːn', 'Fardin': 'fɑːɹdˈæn', 'attractiveness increases or decreases': 'ɐtɹˈæktɪvnəs ɪnkɹˈiːsᵻz ɔːɹ diːkɹˈiːsᵻz', "Gutenberg's": 'ɡˈuːtənbˌɜːɡz', 'music uses': 'mjˈuːzɪk jˈuːzᵻz', 'gamelan': 'ɡˈæməlˌæn', 'transfer the sound': 'tɹænsfˈɜː ðə sˈaʊnd'})  # 2018 9월 고2(2018-09-g2)
PRON.update({'disclosure increases': 'dɪsklˈoʊʒɚɹ ɪŋkɹˈiːsᵻz', 'adaptation increases': 'ˌædæptˈeɪʃən ɪŋkɹˈiːsᵻz', 'technology increases': 'tɛknˈɑːlədʒi ɪŋkɹˈiːsᵻz', 'produce and distribute': 'pɹədˈuːs ænd dɪstɹˈɪbjuːt', 'Mugabe': 'muːɡˈɑːbi', 'McKinsey': 'məkˈɪnzi', 'Académie Julian': 'ˌækədəmˈiː ʒˌuːliˈɑːn', 'Rongemo': 'ɹˈɔːŋɡəmoʊ', 'Malmö': 'mˈælmoʊ'})  # 2018 3월 고2(2018-03-g2)
PRON.update({'doctorate': 'dˈɑːktəɹət', 'record amounts': 'ɹᵻkˈɔːɹd ɐmˈaʊnts', 'Uruk': 'ˈʊɹʊk', 'Halet': 'hˌɑːlˈɛt', 'Cambel': 'tʃɑːmbˈɛl', 'Ceyhan': 'dʒeɪhˈɑːn', 'Karatepe': 'kˌɑːɹɑːtˈɛpeɪ', 'red A at': 'ɹˈɛd ˈeɪ æt', "husband's resume": 'hˈʌsbəndz ɹˈɛzəmˌeɪ', 'woman read the': 'wˈʊmən ɹˈɛd ðə'})  # 2018 6월 고2(2018-06-g2)
PRON.update({'Upagrah': 'ˈʊpəɡɹə', 'Gulab': 'ɡʊlˈɑːb', 'Kaul': 'kˈaʊl', 'José': 'ʒuːzˈɛ', 'Saramago': 'sˌɑːɹəmˈɑːɡoʊ', "Saramago's": 'sˌɑːɹəmˈɑːɡoʊz', 'Diário': 'diˈɑːɹioʊ', 'Notícias': 'nətˈiːsiəs', 'Blimunda': 'blɪmˈʊndə', 'to frequent': 'tə fɹiːkwˈɛnt', 'often construct': 'ˈɔfən kənstɹˈʌkt', 'forward and use': 'fˈɔːɹwɚd ænd jˈuːz'})  # 2024 5월 고3(2024-05-g3)
# 읽기 전에 글자를 바꿔 줄 것: 로마 숫자(세계대전), 철자 읽기, 약어, 천 단위 쉼표, 연도(1100~1999)
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
PRON.update({'Kahneman': 'kˈɑːnəmən', 'Beebe': 'bˈiːbi', 'Kabat-Zinn': 'kəbˈæt zˈɪn', 'Murray': 'mˈɜːɹi', 'Gell-Mann': 'ɡˈɛl mˈæn', 'Hygge': 'hˈuːɡə', 'hygge': 'hˈuːɡə', 'Iyengar': 'ˌiːjɛŋɡˈɑːɹ', 'nonrepudiable': 'nˌɑːnɹᵻpjˈuːdiəbəl', 'pseudonymously': 'suːdˈɑːnəməsli', 'pseudonymous': 'suːdˈɑːnəməs', 'Tanzania': 'tˌænzənˈiːə', 'humans actually live': 'hjˈuːmənz ˈæktʃuːəli lˈɪv', 'will live and die': 'wɪl lˈɪv ænd dˈaɪ', 'to live in': 'tə lˈɪv ɪn'})  # 2018 11월 고2(2018-11-g2)

def two(n):
    if n < 20: return ONES[n]
    return TENS[n // 10] + ('-' + ONES[n % 10] if n % 10 else '')
def year(m):
    y, plural = int(m.group(1)), m.group(2)
    hi, lo = divmod(y, 100)
    if lo == 0: return two(hi) + (' hundreds' if plural else ' hundred')
    w = two(hi) + ' ' + ('oh ' + ONES[lo] if lo < 10 else two(lo))
    if plural: w = w[:-1] + 'ies' if w.endswith('y') else w + 's'
    return w
TEXTFIX = [(r'\b12345678\b', 'one two three four five six seven eight'), (r'\b123456\b', 'one two three four five six'), (r'\b12345\b', 'one two three four five'), (r'\bWorld War II\b', 'World War Two'), (r'\bWorld War I\b', 'World War One'),
           (r'\bWilliam I\b', 'William the First'), (r'\bK-A-T-Y\b', 'K, A, T, Y'), (r'\bEI\b', 'E I'), (r'\bUMD\b', 'U M D'),
           (r'\bi\.e\.', 'that is'), (r'\be\.g\.', 'for example'), (r'\bIQ\b', 'I Q'),
           (r'^(?:Host|Reporter|Interviewer|Dr\. [A-Z][a-z]+):\s*', ''), (r'10⁴', 'ten to the fourth power'), (r'26⁶', 'twenty-six to the sixth power'), (r'90²⁰', 'ninety to the twentieth power'), (r'mathfirst,Englishlater', 'math first, English later'), (r'mathfirstenglishlater', 'math first english later'), (r'(?<=\d),(?=\d{3}\b)', ''), (r'\b1950-1953\b', 'nineteen fifty to nineteen fifty-three'), (r'\b(1[1-9]\d\d)(s?)\b', year)]
TEXTFIX.insert(0, (r'\b(\d{1,2}):(\d\d)(?=\s*[ap]\.m\.)', lambda m: two(int(m.group(1))) + ('' if m.group(2) == '00' else ' ' + (('oh ' + ONES[int(m.group(2))]) if int(m.group(2)) < 10 else two(int(m.group(2)))))))  # 시각 9:00 a.m. → nine a.m., 12:30 p.m. → twelve thirty p.m.(ce2kim 2과 7번)
TEXTFIX[:0] = [(r'\b660m\b', '660 meters'), (r'\bhim/herself\b', 'him or herself'), (r'A \$50 billion plan', 'A fifty billion dollar plan'), (r'\b80 - 90 percent', '80 to 90 percent')]  # 2021 6월 고1
TEXTFIX[0:0] = [(r'\$10\.8 billion AUD', 'ten point eight billion Australian dollars'), (r'\$9\.99 billion USD', 'nine point nine nine billion U S dollars'), (r'\$1,250 AUD', 'twelve hundred and fifty Australian dollars'), (r'\$1,156 USD', 'eleven hundred and fifty-six U S dollars'), (r'541-567-1234', 'five four one, five six seven, one two three four'), (r'H₂O', 'H two O'), (r'28 \+ 14 = 42', 'twenty-eight plus fourteen equals forty-two')]  # 2021년 3월 고1(18·24·37번)
TEXTFIX[:0] = [(r'\b3:23\b', 'three twenty-three'), (r'\b60 mg\b', '60 milligrams')]  # 2021 9월 고1
TEXTFIX[:0] = [(r'\bwww\.protectanimal\.org', 'w w w dot protect animal dot org'), (r'\b10kg box', 'ten kilogram box')]  # 2021 6월 고2(18·43-45번)
TEXTFIX[:0] = [(r'\band/or\b', 'and or')]  # 2021 3월 고2(29번)
TEXTFIX[:0] = [(r'\bvs\.', 'versus'), (r'\(Na\)', 'N A'), (r'\b145 bus\b', 'one forty-five bus')]  # 2021 11월 고2
TEXTFIX[:0] = [(r'\bH-h-hello\b', 'Huh, huh, hello'), (r'\b14-18 months', '14 to 18 months'), (r'\b9/11\b', 'nine eleven'), (r'\bApril 30, 1961', 'April thirtieth, 1961'), (r'18\.3°C', 'eighteen point three degrees Celsius')]  # 2020 9월 고1
TEXTFIX[:0] = [(r'\bSt\. Louis\b', 'Saint Louis')]  # 2020 11월 고1
TEXTFIX[:0] = [(r'\bFischer-Byrne\b', 'Fischer Byrne'), (r"\bHuygens' wide", 'Huygens wide'), (r'\b1-5 million\b', 'one to five million')]  # 2020 3월 고2
TEXTFIX[:0] = [(r'(?<=[,;]) / ', ' '), (r'\bLuther King Jr\. ', 'Luther King Junior '), (r'\b100-200\b', 'one hundred to two hundred'), (r'\b24/7\b', 'twenty-four seven'), (r'\$4\.30\b', 'four dollars and thirty cents'), (r'\$300\b', 'three hundred dollars')]  # 2020 6월 고2
PRON.update({'use anger': 'jˈuːz ˈæŋɡɚ', 'use the later': 'jˈuːz ðə lˈeɪɾɚ', 'neurochemicals': 'nˌʊɹoʊkˈɛmɪkəlz'})  # 2020 9월 고2(2020-09-g2)
TEXTFIX[:0] = [(r'\b2\.5-hour\b', 'two and a half hour'), (r'\be\.g\.,', 'for example,'), (r'\btrip-hammer\b', 'trip hammer'), (r' \. \. \. ', ', ')]  # 2020 9월 고2
TEXTFIX[:0] = [(r'\bSt\. (?=Roma|Benno)', 'Saint '), (r'\bMs\. ', 'Miz ')]  # 2019 3월 고1
TEXTFIX[:0] = [(r'\b2010s\b', 'twenty tens')]  # 2019 6월 고1 31번
TEXTFIX += [(r'\b1/3\b', 'one third'), (r'\b1/25\b', 'one twenty-fifth'), (r'\$(\d+)(?![\d.,]*\d)', r'\1 dollars')]  # 2019 11월 고1(40번)
TEXTFIX[:0] = [(r'\bFactCheck\.org\b', 'fact check dot org')]  # 2019 9월 고1
TEXTFIX[:0] = [(r'having someone read to you', 'having someone reed to you'), (r'\bA\. Y\.(?=\))', 'A Y'), (r'\bA\. Y\.', 'A Y')]  # 2019 3월 고2 25번
TEXTFIX[:0] = [(r'A \$1 million prize', 'A one million dollar prize'), (r'damien@st_andrews\.ac\.uk', 'damien at S T underscore andrews dot A C dot U K'), (r'\bSt\. Andrew', 'Saint Andrew')]  # 2019 9월 고2
TEXTFIX[:0] = [(r'\bMarch 15, 2018', 'March fifteenth, 2018'), (r'\bresearch/report\b', 'research report')]  # 2018 3월 고1
TEXTFIX[:0] = [(r'€8\.00\b', 'eight euros'), (r'€7\.99\b', 'seven euros ninety-nine')]  # 2018 11월 고1 22번
PRON.update({'trainee': 'tɹeɪnˈiː', 'Palestrina': 'pˌælᵻstɹˈiːnə', 'Avila': 'ˈɑːvᵻlə', 'Luis': 'luːˈiːs', 'Wilhemina': 'wˌɪləmˈiːnə', 'Tanzania': 'tˌænzənˈiːə', 'Birdseye': 'bˈɜːdzaɪ', 'also use': 'ˈɔːlsoʊ jˈuːz'})  # 2018 6월 고1(2018-06-g1)
TEXTFIX[:0] = [(r'\b022-807-4725\b', 'zero two two, eight oh seven, four seven two five'), (r'\$500,000', 'five hundred thousand dollars'), (r'\bJohn D\. Rock', 'John D Rock')]  # 2018 6월 고1
TEXTFIX[:0] = [(r'\b9:00 A\.M\. one day', 'nine a.m. one day')]  # 2018 9월 고1 31번
TEXTFIX[:0] = [(r'\bMay 3, 2018\b', 'May third, 2018'), (r"\b70's\b", 'seventies'), (r"\b60's\b", 'sixties'), (r'\b2000s\b', 'two thousands')]  # 2018 6월 고2
PRON.update({'Merleau-Ponty': 'mɛɹlˌoʊ pɔːntˈiː', "Merleau-Ponty's": 'mɛɹlˌoʊ pɔːntˈiːz', 'Bebchuk': 'bˈɛbtʃʌk', 'distal': 'dˈɪstəl', 'data rich': 'dˈeɪɾə ɹˈɪtʃ', 'and increase social': 'ænd ɪŋkɹˈiːs sˈoʊʃəl'})  # 2026 10월 고3(2026-10-g3)
PRON.update({'reproductive overrun': 'ɹᵻpɹədˈʌktɪv ˈoʊvɚɹˌʌn', 'heart transplant': 'hˈɑːɹt tɹˈænsplænt', 'étrange': 'eɪtɹˈɑːnʒ', 'pastiches': 'pæstˈiːʃᵻz', 'affix': 'ˈæfɪks', 'Amos': 'ˈeɪməs', 'Macherey': 'mˌæʃəɹˈeɪ', 'imagistic-categorial': 'ˌɪmɪdʒˈɪstɪk kˌæɾɪɡˈɔːɹiəl', 'and the "imagistic" possibilities': 'ænd ðə "ˌɪmɪdʒˈɪstɪk" pˌɑːsəbˈɪlᵻɾiz', 'consistently update their': 'kənsˈɪstəntli ˌʌpdˈeɪt ðɛɹ', 'the designer lives, uses': 'ðə dɪzˈaɪnɚ lˈɪvz, jˈuːzᵻz', 'to a close': 'tʊ ɐ klˈoʊz', 'and read a friend': 'ænd ɹˈɛd ɐ fɹˈɛnd'})  # 2026 3월 고3(2026-03-g3)
TEXTFIX[:0] = [(r'\buser/occupant', 'user or occupant')]  # 2026 3월 고3 33번
PRON.update({'evocations': 'ˌɛvəkˈeɪʃənz', 'instead is use the language': 'ɪnstˈɛd ɪz jˈuːz ðə lˈæŋɡwɪdʒ', 'and live where their parents live': 'ænd lˈɪv wˌɛɹ ðɛɹ pˈɛɹənts lˈɪv', 'involves elaborate signaling': 'ɪnvˈɑːlvz ᵻlˈæbɚɹət sˈɪɡnəlɪŋ', 'technologies to combat': 'tɛknˈɑːlədʒiz tə kəmbˈæt', 'ratings systems present': 'ɹˈeɪɾɪŋz sˈɪstəmz pɹᵻzˈɛnt', 'commandeered': 'kˌɑːməndˈɪɹd', 'Biehtsejávrre': 'bˈiːɛtseɪjˌɑːvɹeɪ'})  # 2026 7월 고3(2026-07-g3)
TEXTFIX[:0] = [(r'\bHouse VI\b', 'House Six')]  # 2026 7월 고3 32번
PRON.update({'sclera': 'sklˈɛɹə', 'Tomasello': 'tˌɑːməsˈɛloʊ', 'Matisse': 'mætˈiːs', 'Delaunay': 'dəlɔːnˈeɪ', 'Schule für Bildende Kunst': 'ʃˈuːlə fˈʊɹ bˈɪldəndə kˈʊnst', 'Jean-Paul': 'ʒˈɑːn pˈɔːl', 'Sartre': 'sˈɑːɹtɹə', 'Uexküll': 'ˈʊkskʊl', 'Kriszat': 'kɹˈɪsæt', 'subtending': 'səbtˈɛndɪŋ', 'forms permit': 'fˈɔːɹmz pɚmˈɪt', 'Jørgen Leth': 'jˈɜːɹɡən lˈɛt', "Leth's": 'lˈɛts', 'Chauvet': 'ʃoʊvˈeɪ', 'use available evidence': 'jˈuːz ɐvˈeɪləbəl ˈɛvɪdəns', 'science writers use': 'sˈaɪəns ɹˈaɪɾɚz jˈuːz', "Badiou's": 'bˌɑːdjˈuːz'})  # 2025 3월 고3(2025-03-g3)
PRON.update({'biomes': 'bˈaɪoʊmz', 'cooperate and coordinate with': 'koʊˈɑːpɚɹˌeɪt ænd koʊˈɔːɹdᵻnˌeɪt wɪð', 'coordinated flushing': 'koʊˈɔːɹdᵻnˌeɪɾᵻd flˈʌʃɪŋ', 'Ludwig van': 'lˈuːdvɪɡ væn'})  # 2022년 6월 고3(2022-06-g3)
TEXTFIX[:0] = [(r'\bda-da-da-DUM\b', 'da da da dum'), (r'\bcue\(s\)', 'cues'), (r'\(1784, 1856\)', '(1784 to 1856)')]  # 2022년 6월 고3 26·34·39번
PRON.update({'Antigone': 'æntˈɪɡəni', 'Sophocles': 'sˈɑːfəkliːz', 'barometric': 'bˌæɹəmˈɛtɹɪk', 'Cleveland-Marshall': 'klˈiːvlənd mˈɑːɹʃəl', 'credible to estimate': 'kɹˈɛdəbəl tʊ ˈɛstᵻmˌeɪt'})  # 2019 9월 고3(2019-09-g3)
BLOCK = '/* ==== SAUDIO:START ==== */\n{}\n/* ==== SAUDIO:END ==== */'

TEXTFIX[:0] = [(r'\$75,000', 'seventy-five thousand dollars'), (r'\$200 cash', 'two hundred dollars cash'), (r'a \$100 bill', 'a one hundred dollar bill'), (r'\$1 off one jar', 'one dollar off one jar'), (r'a \$34 million increase', 'a thirty-four million dollar increase')]  # 2018 11월 고2

PRON.update({'often use distinct': 'ˈɔfən jˈuːz dɪstˈɪŋkt', 'Use my spare': 'jˈuːz maɪ spˈɛɹ', 'Croix de Guerre': 'kɹwˈɑː də ɡˈɛɹ', 'Bourdieu': 'bʊɹdjˈuː', 'La distinction': 'lɑː dˌɪstæŋksjˈoʊn', 'Sitala': 'sˈiːtələ', 'ershí': 'ˌɑːɹʃˈɜː', 'let live': 'lˈɛt lˈɪv'})  # 2026 5월 고3(2026-05-g3)
TEXTFIX[:0] = [(r'his/her', 'his or her'), (r's/he', 'she or he')]  # 2026 5월 고3 34번
PRON.update({'and use the fact': 'ænd jˈuːz ðə fˈækt', 'or use a particular': 'ɔːɹ jˈuːz ɐ pɚtˈɪkjʊlɚ', 'more elaborate and': 'mˈɔːɹ ᵻlˈæbɚɹət ænd', 'innocuous': 'ɪnˈɑːkjuːəs', 'compounded': 'kəmpˈaʊndᵻd', 'will impact the ground': 'wɪl ɪmpˈækt ðə ɡɹˈaʊnd', 'coloratus': 'kˌoʊləɹˈɑːtəs', 'colorado': 'kˌoʊləɹˈɑːdoʊ', 'krasnyy': 'kɹˈɑːsni', 'krasivy': 'kɹɑːsˈiːvi', 'Euripides': 'jʊɹˈɪpᵻdˌiːz'})  # 2027학년도 6월 모의평가(2026-06-g3)
PRON.update({'Balzac': 'bˈɔːlzæk', "Balzac's": 'bˈɔːlzæks', 'Seinfeld': 'sˈaɪnfɛld', 'picture transports': 'pˈɪktʃɚ tɹænspˈɔːɹts', 'information conflicts': 'ˌɪnfɚmˈeɪʃən kənflˈɪkts', 'Maloney': 'məlˈoʊni', "Maloney's": 'məlˈoʊniz'})  # 2027학년도 9월 모의평가(2026-09-g3)
TEXTFIX[:0] = [(r'\bUC Berkeley', 'U C Berkeley'), (r'\b400˚C', '400 degrees Celsius'), (r'\bWile E\. ', 'Wile E '), (r"'60s\b", 'sixties')]  # 2026 6월·9월 고3

PRON.update({'Theia': 'θˈiːə', 'Octavio Paz': 'oʊktˈɑːvioʊ pˈɑːz', 'Paz served': 'pˈɑːz sˈɜːvd', 'Paz won': 'pˈɑːz wˈʌn', 'Habermas': 'hˈɑːbɚmˌɑːs', "Habermas's": 'hˈɑːbɚmˌɑːsᵻz', 'Xuanzang': 'ʃwˌɑːndzˈɑːŋ', 'signaller': 'sˈɪɡnəlɚ', 'signalling': 'sˈɪɡnəlɪŋ', 'Diurnal': 'daɪˈɜːnəl', 'He Jiankui': 'hˈʌ dʒjˌɑːnkwˈeɪ', 'Würzburg': 'vˈʊɹtsbɜːɡ', 'advocates of': 'ˈædvəkəts ʌv', 'same advocates': 'sˈeɪm ˈædvəkəts'})  # 2025 5월 고3(2025-05-g3)
TEXTFIX[:0] = [(r'\bday/night\b', 'day night'), (r'\blight/dark\b', 'light dark')]  # 2025 5월 고3 35번
PRON.update({'mouth coordinate': 'mˈaʊθ koʊˈɔːɹdᵻnˌeɪt', 'Horowitz': 'hˈɔːɹəwˌɪts', 'Mahoney': 'məhˈoʊni', 'often use the word': 'ˈɔfən jˈuːz ðə wˈɜːd', "l'obligation d'information": 'lˌɔːbliɡɑːsjˈoʊn dˌænfɔːɹmɑːsjˈoʊn', 'Milonga': 'mɪlˈɔːŋɡə', 'suppress affects': 'səpɹˈɛs ˈæfɛkts', 'our affects': 'ˌaʊɚɹ ˈæfɛkts'})  # 2025 10월 고3
TEXTFIX[:0] = [(r'\bNACGN\b', 'N A C G N')]  # 2025 10월 고3 26번
PRON.update({'recognize that contests': 'ɹˈɛkəɡnˌaɪz ðæt kˈɑːntɛsts', 'insects use alarm': 'ˈɪnsɛkts jˈuːz ɐlˈɑːɹm', 'cantharidin': 'kænθˈæɹɪdɪn', 'aposematic': 'ˌæpəsəmˈæɾɪk', 'ecotourists': 'ˈiːkoʊtˌʊɹɹɪsts', 'has been read': 'hˈæzbiːn ɹˈɛd', 'He read their tags': 'hiː ɹˈɛd ðɛɹ tˈæɡz'})  # 2025 7월 고3(2025-07-g3)
TEXTFIX[:0] = [(r'\$14\.80', 'fourteen dollars and eighty cents'), (r'\$133\.20', 'one hundred thirty-three dollars and twenty cents'), (r'\$119\.88', 'one hundred nineteen dollars and eighty-eight cents'), (r"'on read'", 'on red')]  # 2025 7월 고3 20·41-42번

PRON.update({'Brillat-Savarin': 'bɹiːjˈɑː sˌævəɹˈæn', "Brillat-Savarin's": 'bɹiːjˈɑː sˌævəɹˈænz', "Peindre non la chose, mais l'effet qu'elle produit": 'pˈændɹə nˈoʊn lɑː ʃˈoʊz, mˈeɪ leɪfˈeɪ kˈɛl pɹoʊdwˈiː', "Broch's": 'bɹˈɔːks', 'Adrianne': 'ˌeɪdɹiˈæn', 'expand or contract': 'ɛkspˈænd ɔːɹ kəntɹˈækt', 'live a satisfying life': 'lˈɪv ɐ sˈæɾɪsfˌaɪɪŋ lˈaɪf'})  # 2025 6월 고3(2025-06-g3)
TEXTFIX[:0] = [(r'\[t\]ell me', 'tell me')]  # 2025 6월 고3 24번
PRON.update({'Epictetus': 'ˌɛpɪktˈiːɾəs', 'Ilya': 'ˈɪljə', 'Prigogine': 'pɹɪɡˈoʊʒiːn', 'ao': 'ˈɑːoʊ', 'shingoo': 'ʃˈɪŋɡoʊ', 'aka': 'ˈɑːkə', 'kiiro': 'kˈiːɹoʊ', 'reworking': 'ɹiːwˈɜːkɪŋ'})  # 2024 3월 고3
PRON.update({'Ignace': 'iːnjˈɑːs', 'Paderewski': 'pˌædəɹˈɛfski', 'Milica': 'mˈiːlɪtsə', 'Milosavljevic': 'mˌiːloʊsˈɑːvljəvɪtʃ', 'Mayr': 'mˈaɪɚ', 'Wong': 'wˈɔːŋ', "Wong's": 'wˈɔːŋz', 'claim to progress': 'klˈeɪm tə pɹˈɑːɡɹɛs'})  # 2023 7월 고3(2023-07-g3)
TEXTFIX[:0] = [(r'scale of 1(?:–|, )15', 'scale of one to fifteen'), (r'\bsleep/wake\b', 'sleep wake')]  # 2023 7월 고3 38·40번
TEXTFIX[:0] = [(r'\bLewis Ltd\. every\b', 'Lewis Limited every'), (r'\bLewis Ltd\.', 'Lewis Limited.'), (r'\bE = mc²', 'E equals M C squared'), (r'\bSD > PD\b', 'S D is greater than P D'), (r'\burban/suburban\b', 'urban and suburban')]  # 2024 3월 고3 18·23·37번

PRON.update({'Mendes': 'mˈɛndɛz', 'Hegel': 'hˈeɪɡəl', "Hegel's": 'hˈeɪɡəlz', 'Molière': 'mˌoʊljˈɛɹ', 'Derrida': 'dˌɛɹɪdˈɑː', 'Josef Frank': 'jˈoʊsəf fɹˈæŋk', "Le Corbusier's": 'lə kɔːɹbˈuːzieɪz', 'objects to impact': 'ˈɑːbdʒɛkts tʊ ɪmpˈækt', 'product can increase or decrease': 'pɹˈɑːdʌkt kæn ɪŋkɹˈiːs ɔːɹ dᵻkɹˈiːs', 'creating elaborate structures': 'kɹiːˈeɪɾɪŋ ᵻlˈæbɚɹət stɹˈʌktʃɚz', 'animot': 'ˌænɪmˈoʊ', 'mot': 'mˈoʊ', 'representor': 'ɹˌɛpɹᵻzˈɛntɚ'})  # 2023 4월 고3(2023-04-g3)

PRON.update({'Festinger': 'fˈɛstɪŋɚ', "Festinger's": 'fˈɛstɪŋɚz', 'functions to separate rooms': 'fˈʌŋkʃənz tə sˈɛpɹət ɹˈuːmz', 'couturier': 'kuːtˈʊɹieɪ', 'resprouting': 'ɹiːspɹˈaʊɾɪŋ', 'reseeding': 'ɹiːsˈiːdɪŋ', 'psychologists use this term': 'saɪkˈɑːlədʒˌɪsts jˈuːz ðɪs tˈɜːm', 'Amitav': 'ˈɑːmɪtˌɑːv', 'Ghosh': 'ɡˈoʊʃ', 'coral reefs, uses': 'kˈɔːɹəl ɹˈiːfs, jˈuːzᵻz'})  # 2023학년도 9월 모의평가(2022-09-g3)
PRON.update({'Uhuru': 'uːhˈʊɹuː', 'Kuleshov': 'kˈuːləʃˌɔːf', 'whether inter': 'wˈɛðɚɹ ˈɪntɚ', 'Meharry': 'məhˈæɹi', 'today exploit': 'tədˈeɪ ɛksplˈɔɪt', 'UNEP': 'jˈuːnɛp', 'UNEP estimates': 'jˈuːnɛp ˈɛstᵻmˌeɪts', 'would decrease': 'wʊd dᵻkɹˈiːs', 'Maskelyne': 'mˈæskəlɪn', 'Las Vegas buffet': 'lˌɑːs vˈeɪɡəs bəfˈeɪ'})  # 2021 10월 고3(2021-10-g3)
TEXTFIX[:0] = [(r'\s*─\s*', ', '), (r'^Mt\. ', 'Mount '), (r'\binter- or intra-plate', 'inter or intra-plate'), (r'\bRiverside-Meharry', 'Riverside Meharry'), (r'up to \$12,500 worth', 'up to twelve thousand five hundred dollars worth')]  # 2021 10월 고3


PRON.update({'Pleistocene': 'plˈaɪstəsˌiːn', 'Zhutwasi': 'ʒuːtwˈɑːsi', 'Apgar': 'ˈæpɡɑːɹ', 'Makaha': 'mˈɑːkəhˌɑː', 'Kalahari': 'kˌæləhˈɑːɹi', 'par excellence': 'pˌɑːɹ ˌɛksəlˈɑːns'})  # 2020 3월 고3(2020-03-g3)
TEXTFIX[:0] = [(r'watsonorchestra@wco\.org', 'watson orchestra, at, w c o dot org'), (r'\bhe/she\b', 'he or she'), (r'Ju/’hoansi|Ju/\'hoansi', 'Zhutwasi')]  # 2020 3월 고3

PRON.update({'skills separate good': 'skˈɪlz sˈɛpɚɹˌeɪt ɡˈʊd', 'Maeterlinck': 'mˈeɪɾɚlˌɪŋk', 'La Princesse Maleine': 'lɑː pɹænsˈɛs mɑːlˈɛn', 'The Princess Maleine': 'ðə pɹˈɪnsɛs mɑːlˈɛn', "L'Oiseau bleu": 'lwɑːzˈoʊ blˈʌ', 'in Nice, France': 'ɪn nˈiːs, fɹˈæns', 'adversaries': 'ˈædvɚsˌɛɹiz', 'also use them as': 'ˈɔːlsoʊ jˈuːz ðˌɛm æz', 'industry uses colors': 'ˈɪndʌstɹi jˈuːzᵻz kˈʌlɚz', 'Faced with': 'fˈeɪst wɪð', 'subsidiary': 'səbsˈɪdiˌɛɹi'})  # 2018 4월 고3(2018-04-g3)
TEXTFIX[:0] = [(r"pratfall effect,' which", 'pratfall effect, which'), (r'\bAugust 29, 1862', 'August twenty-ninth, 1862'), (r'\bMay 6, 1949', 'May sixth, 1949')]  # 2018 4월 고3 25·35번
PRON.update({'Baudouin': 'bˈoʊdwæn', 'Serge': 'sˈɛɹʒ', 'Moscovici': 'mˌɑːskəvˈiːtʃi', 'Enrico Fermi': 'ɛnɹˈiːkoʊ fˈɛɹmi', 'convey affect': 'kənvˈeɪ ˈæfɛkt', 'Homo sapiens': 'hˈoʊmoʊ sˈeɪpiənz', 'mercilessly exploit': 'mˈɜːsiləsli ɛksplˈɔɪt', 'discount distant': 'dɪskˈaʊnt dˈɪstənt'})  # 2019학년도 수능(suneung-2018-11)
TEXTFIX[:0] = [(r'\bMr\. Reese', 'Mister Reese'), (r'\bi\.e\. the', 'that is, the'), (r'\be\.g\. Christianity', 'for example, Christianity'), (r'consumption/return', 'consumption or return'), (r'6−2', 'six minus two')]  # 2019학년도 수능 18·32·34·40번

def clean(t):
    t = re.sub(r'<[^>]+>', '', t)
    t = html.unescape(t)
    t = t.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    t = t.replace('―', ', ').replace('—', ', ').replace('–', ', ').replace('…', '...')
    return re.sub(r'\s+', ' ', t).strip()

PRON.update({'strongly object': 'stɹˈɔŋli əbdʒˈɛkt', 'they both use': 'ðeɪ bˈoʊθ jˈuːz', 'clothing decrease': 'klˈoʊðɪŋ dᵻkɹˈiːs', 'Birds use many': 'bˈɜːdz jˈuːz mˈɛni', 'molecules increases': 'mˈɑːlɪkjˌuːlz ɪnkɹˈiːsᵻz', 'cuneiform': 'kjˈuːnɪfˌɔːɹm', 'ideographic': 'ˌɪdioʊɡɹˈæfɪk', 'fungi': 'fˈʌŋɡaɪ', 'Jonathan Berger': 'dʒˈɑːnəθən bˈɜːɡɚ', 'MP3s': 'ˌɛmpˈiː θɹˈiːz', 'elaiosome': 'ᵻlˈaɪəsˌoʊm', 'updrafts': 'ˈʌpdɹˌæfts', 'pastiche': 'pæstˈiːʃ', 'Rosmira fedele': 'ɹɑːzmˈɪɹə fədˈeɪleɪ', 'Vivaldi': 'vɪvˈɑːldi', 'Battista Pergolesi': 'bətˈiːstə pˌɜːɡəlˈeɪsi', 'Adolph Hasse': 'ˈeɪdɑːlf hˈɑːsə'})  # 2021 4월 고3(2021-04-g3)
TEXTFIX[:0] = [(r'\bcolumns, read from', 'columns, red from'), (r'a \$27\.50 product', 'a twenty-seven dollar and fifty cent product'), (r'\bPh\.D\.', 'P H D')]  # 2021 4월 고3

PRON.update({'Farish': 'fˈæɹɪʃ', 'Pulitzer': 'pˈʊlɪtsɚ', 'compresses': 'kˈɑːmpɹɛsᵻz', 'as size increases': 'æz sˈaɪz ɪnkɹˈiːsᵻz', 'alternate sources': 'ˈɔːltɚnət sˈɔːɹsᵻz'})  # 2018 10월 고3(2018-10-g3)
TEXTFIX[:0] = [(r'\bAugust 12, 1994', 'August twelfth, 1994'), (r'\ba \.400 batting', 'a four hundred batting'), (r'\bGriffey, Jr\.,', 'Griffey Junior,')]  # 2018 10월 고3 29번

def sentences(src):
    data = re.search(r'DATA:START ==== \*/([\s\S]*?)/\* ==== DATA:END', src).group(1)
    part = data.split('sentences:', 1)[1].split('\n  ],', 1)[0]
    out = []
    for m in re.finditer(r"\{ en: '((?:[^'\\]|\\.)*)'", part):
        out.append(m.group(1).replace("\\'", "'"))
    return out

PRON.update({'saola': 'sˈaʊlə', 'Bickerton': 'bˈɪkɚtən', 'Djursholm': 'jˈʊɹʃhoʊlm', 'critics sometimes use': 'kɹˈɪɾɪks sˈʌmtaɪmz jˈuːz', 'Vogelstein': 'vˈoʊɡəlstˌaɪn', "Vogelstein's": 'vˈoʊɡəlstˌaɪnz', 'Zhong': 'dʒˈʊŋ'})  # 2018 7월 고3(2018-07-g3)
TEXTFIX[:0] = [(r'\bMr\. Fisher', 'Mister Fisher'), (r'\$5 million accounts than \$100 million', 'five million dollar accounts than one hundred million dollar'), (r'"W_ _H"', '"W, blank, blank, H,"'), (r'"S_ _P"', '"S, blank, blank, P,"')]  # 2018 7월 고3 18·20·40번

PRON.update({'biographers use': 'baɪˈɑːɡɹəfɚz jˈuːz', 'Historians use': 'hɪstˈɔːɹiənz jˈuːz', 'Males construct': 'mˈeɪlz kənstɹˈʌkt', 'Endler': 'ˈɛndlɚ', 'biota': 'baɪˈoʊɾə', 'alternatives, a and b': 'ɔːltˈɜːnətˌɪvz, ˈeɪ ænd bˈiː', 'prefers a and': 'pɹɪfˈɜːz ˈeɪ ænd'})  # 2026학년도 9월 모의평가(2025-09-g3)
TEXTFIX[:0] = [(r'classroom 502', 'classroom five oh two'), (r'classroom 103', 'classroom one oh three'), (r'\b2:1 or 1:2', 'two to one or one to two'), (r'from 3:00 to 3:30', "from three o'clock to three thirty")]  # 2026학년도 9월 모의평가 18·21·41-42번

PRON.update({'picturemaking': 'pˈɪktʃɚmˌeɪkɪŋ', 'Artists use images': 'ˈɑːɹɾɪsts jˈuːz ˈɪmɪdʒᵻz', 'Louis Leakey': 'lˈuːɪs lˈiːki', 'africanus': 'ˌæfɹɪkˈɑːnəs', 'Rusinga': 'ɹuːsˈɪŋɡə', 'Zinjanthropus': 'zɪndʒˈænθɹəpəs', 'Paranthropus': 'pɚɹˈænθɹəpəs', 'boisei': 'bˈɔɪziˌaɪ', 'neuropathways': 'nˈʊɹoʊpˌæθweɪz', 'and use these hints': 'ænd jˈuːz ðiːz hˈɪnts', 'Mlodinow': 'məlˈɑːdɪnˌoʊ', 'Koethe': 'kˈeɪɾi', 'similitude': 'sᵻmˈɪlɪtˌuːd', 'take A to be a sign': 'tˈeɪk ˈeɪ təbi ɐ sˈaɪn', 'between A and B, A is a sign': 'bᵻtwˌiːn ˈeɪ ænd bˈiː, ˈeɪ ɪz ɐ sˈaɪn'})  # 2024 10월 고3(2024-10-g3)
TEXTFIX[:0] = [(r'\bet al\. ', 'et al '), (r'technologies/systems', 'technologies and systems'), (r'\bT\. S\. Eliot', 'T S Eliot'), (r'\bMr\. Snowman', 'Mister Snowman')]  # 2024 10월 고3

PRON.update({'Duluth': 'dəlˈuːθ', 'Magoo': 'məɡˈuː', 'MAGOO': 'məɡˈuː', 'Udall read': 'jˈuːdɔːl ɹˈɛd', 'Herald read': 'hˈɛɹəld ɹˈɛd', 'Use the movies': 'jˈuːz ðə mˈuːvɪz', 'Plants use photosynthesis': 'plˈænts jˈuːz fˌoʊɾoʊsˈɪnθəsˌɪs', 'managers use less': 'mˈænɪdʒɚz jˈuːz lˈɛs', 'consumer use': 'kənsˈuːmɚ jˈuːz', 'greatly impacts': 'ɡɹˈeɪtli ɪmpˈækts', 'certainly increases': 'sˈɜːʔnli ɪnkɹˈiːsᵻz', 'Carew': 'kəɹˈuː', 'improv': 'ˈɪmpɹɑːv', 'erzieherischer Schatten': 'ɛɹtsˈiːəɹɪʃɚ ʃˈɑːtən', 'get used to it': 'ɡɛt jˈuːst tʊ ɪt'})  # 2024 7월 고3(2024-07-g3)
TEXTFIX[:0] = [(r'streams in 1080', 'streams in ten eighty'), (r'\bMr\. Magoo', 'Mister Magoo'), (r'\bMR\. MAGOO', 'Mister Magoo'), (r'\bA\.L\. Hodgkin and A\.F\. Huxley', 'A L Hodgkin and A F Huxley'), (r'\bU\.S\. (?=Secretary|Senator|Asylum)', 'U S ')]  # 2024 7월 고3

PRON.update({'György': 'dʒˈɜːdʒ', 'Kepes': 'kˈɛpɛʃ', 'Selyp': 'ʃˈeɪp', 'Eger': 'ˈɛɡɛɹ', 'Boas': 'bˈoʊæz', 'Rousseau': 'ɹuːsˈoʊ', 'Ariely': 'ˌæɹiˈɛli', 'gloriosum': 'ɡlˌɔːɹiˈoʊsəm', 'to house his works': 'tə hˈaʊz hɪz wˈɜːks', 'animals use': 'ˈænɪməlz jˈuːz', 'uses a system': 'jˈuːzᵻz ɐ sˈɪstəm', 'posting read': 'pˈoʊstɪŋ ɹˈɛd'})  # 2025학년도 9월 모의평가(2024-09-g3)
TEXTFIX[:0] = [(r'a \$20 coupon', 'a twenty dollar coupon'), (r'\bROC25\b', 'R O C twenty-five'), (r'1940s and 2000s', 'nineteen forties and two thousands')]  # 2025학년도 9월 모의평가 18·24번
PRON.update({'Lefebvre': 'ləfˈɛvɹə', 'Henri': 'ɑːnɹˈiː', 'less-severe': 'lˈɛs sᵻvˈɪɹ', 'that use controlling': 'ðæt jˈuːz kəntɹˈoʊlɪŋ', 'and use a minimum': 'ænd jˈuːz ɐ mˈɪnɪməm'})  # 2024 6월 고3(2024-06-g3)

PRON.update({'overemphasis': 'ˌoʊvɚɹˈɛmfəsɪs', 'Georgy': 'ɡiˈɔːɹɡi', 'Gause': 'ɡˈaʊzə', "Gause's": 'ɡˈaʊzəz', 'Hofstadter': 'hˈɑːfstˌæɾɚ', "Hofstadter's": 'hˈɑːfstˌæɾɚz', 'experience affect': 'ɛkspˈiəɹɪəns ˈæfɛkt', 'to treat affect': 'tə tɹˈiːt ˈæfɛkt', 'experiencing as affect': 'ɛkspˈiəɹɪənsɪŋ æz ˈæfɛkt', 'affect does convey': 'ˈæfɛkt dˈʌz kənvˈeɪ', 'eudaimoniā': 'jˌuːdaɪmˈoʊniə', 'combining eu': 'kəmbˈaɪnɪŋ jˈuː', 'daimon': 'dˈaɪmoʊn', 'to tear the bag': 'tə tˈɛɹ ðə bˈæɡ', 'in the San': 'ɪn ðə sˈæn'})  # 2023 3월 고3(2023-03-g3)
TEXTFIX[:0] = [(r'\b800 - 1,200\b', 'eight hundred to twelve hundred'), (r'\b200m\b', '200 meters'), (r'stationary/exercise', 'stationary or exercise')]  # 2023 3월 고3 18·19·24번

PRON.update({'Gell-Mann': 'ɡˈɛlmˌɑːn', 'Murray': 'mˈɜːɹi', 'Steger': 'stˈiːɡɚ', 'die brücke': 'dˌiː bɹˈʊkə', 'and use them': 'ænd jˈuːz ðˌɛm', 'uses the past': 'jˈuːzᵻz ðə pˈæst', 'present-ing': 'pɹᵻzˈɛntɪŋ', 'perfumer': 'pɚfjˈuːmɚ'})  # 2023 10월 고3(2023-10-g3)
TEXTFIX[:0] = [(r'\bSt\. Paul', 'Saint Paul')]  # 2023 10월 고3 26번

PRON.update({'artists exploit': 'ˈɑːɹɾɪsts ɛksplˈɔɪt'})  # 2024학년도 9월 모의평가(2023-09-g3) 39번
TEXTFIX[:0] = [(r'from 8:00 to 8:30 a\.m\. and from 4:30 to 5:00 p\.m\.', 'from eight to eight thirty a.m. and from four thirty to five p.m.'), (r'info@techville\.edu', 'info at techville dot E D U')]  # 2024학년도 9월 모의평가(2023-09-g3) 18번

PRON.update({'which students use': 'wˌɪtʃ stˈuːdənts jˈuːz', 'compare and contrast': 'kəmpˈɛɹ ænd kəntɹˈæst', 'heart rates increase': 'hˈɑːɹt ɹˈeɪts ɪnkɹˈiːs', 'Kleitman': 'klˈaɪtmən', "Bach's": 'bˈɑːks'})  # 2022 7월 고3(2022-07-g3)
TEXTFIX[:0] = [(r'\$150\b', 'one hundred and fifty dollars'), (r'\bnearly 360°', 'nearly three hundred and sixty degrees'), (r'\bin B Minor\b', 'in B minor'), (r'\bBill Martin Jr\. ', 'Bill Martin Junior ')]  # 2022 7월 고3 20·24·26번

PRON.update({'Ricci': 'ɹˈiːtʃi', 'I read about your business': 'aɪ ɹˈɛd ɐbˌaʊt jʊɹ bˈɪznəs', 'pedagogy': 'pˈɛdəɡˌoʊdʒi', 'primer': 'pɹˈɪmɚ', 'used to carry inside': 'jˈuːst tə kˈæɹi ɪnsˈaɪd', 'bhāvanā': 'bˈɑːvənˌɑː', 'to deliberate change': 'tə dᵻlˈɪbɚɹət tʃˈeɪndʒ', 'Necho': 'nˈiːkoʊ', 'Phoenician': 'fᵻnˈiːʃən', 'Phoenicians': 'fᵻnˈiːʃənz', 'used to seeing': 'jˈuːst tə sˈiːɪŋ', 'history records': 'hˈɪstɚɹi ɹᵻkˈɔːɹdz', 'Erich': 'ˈɛɹɪk', 'separate the motion': 'sˈɛpɚɹˌeɪt ðə mˈoʊʃən', 'use logic': 'jˈuːz lˈɑːdʒɪk', 'elaborate or': 'ᵻlˈæbɚɹət ɔːɹ', 'elaborate displays': 'ᵻlˈæbɚɹət dɪsplˈeɪz', 'elaborate as': 'ᵻlˈæbɚɹət æz', 'religions increase': 'ɹᵻlˈɪdʒənz ɪnkɹˈiːs', 'Chamovitz': 'tʃˈæməvˌɪts', 'Stefano': 'stˈɛfɑːnoʊ', 'Mancuso': 'mæŋkˈuːzoʊ', 'plants use to control': 'plˈænts jˈuːz tə kəntɹˈoʊl', 'and use that information': 'ænd jˈuːz ðæt ˌɪnfɚmˈeɪʃən', 'Amit': 'ˈɑːmɪt', "Amit's": 'ˈɑːmɪts'})  # 2022 3월 고3(2022-03-g3)
TEXTFIX[:0] = [(r'\bNecho II\b', 'Necho the Second'), (r'\b15 September (?=1976)', 'the fifteenth of September, ')]  # 2022 3월 고3 26·32번
PRON.update({'Jean Renoir': 'ʒˈɑːn ɹᵻnwˈɑːɹ', 'Pierre-Auguste': 'pjˈɛɹ ɔːɡˈuːst', 'La Grande Illusion': 'lɑː ɡɹˈɑːnd ˌiːluːzjˈoʊn', 'grows more elaborate': 'ɡɹˈoʊz mˈɔːɹ ᵻlˈæbɚɹət', 'bears live successfully': 'bˈɛɹz lˈɪv səksˈɛsfəli', 'Vianen': 'viːˈɑːnən', 'percepts': 'pˈɜːsɛpts'})  # 2024학년도 6월 모의평가(2023-06-g3)
TEXTFIX[:0] = [(r'\(1894(?:—|–|-|, )\s*1979\)', '(eighteen ninety-four to nineteen seventy-nine)'), (r'\$70,000', 'seventy thousand dollars'), (r'\bi\.e\.,', 'that is,')]  # 2024학년도 6월 모의평가 20·26·41-42번

PRON.update({'mining of lead': 'mˈaɪnɪŋ ʌv lˈɛd', 'San use': 'sˈæn jˈuːz', 'Copernicus': 'kəpˈɜːnɪkəs', 'Eadweard': 'ˈɛdwɚd', 'coordinate our perceptual': 'koʊˈɔːɹdᵻnˌeɪt ˌaʊɚ pɚsˈɛptʃuːəl', 'intellect and affect': 'ˈɪntəlˌɛkt ænd ˈæfɛkt', 'Damasio': 'dəmˈɑːsioʊ', 'Feynman': 'fˈaɪnmən', "Feynman's": 'fˈaɪnmənz', 'biggest advocates': 'bˈɪɡɪst ˈædvəkəts'})  # 2022 10월 고3(2022-10-g3)
TEXTFIX[:0] = [(r'nodisaster@smail\.com', 'no disaster at S mail dot com'), (r'\bJuly 9, 1828', 'July ninth, 1828'), (r'\bU\.S\. one-dollar', 'U S one-dollar'), (r'\bLewis-Williams', 'Lewis Williams')]  # 2022 10월 고3 18·26번

PRON.update({'scientific abstracts': 'saɪəntˈɪfɪk ˈæbstɹækts', 'statist': 'stˈeɪɾɪst', 'Sibelius': 'sᵻbˈeɪliəs', 'Jean Sibelius': 'ʒˈɑːn sᵻbˈeɪliəs', 'colobus': 'kˈɑːləbəs', 'Pangea': 'pændʒˈiːə', 'Galilei': 'ɡˌælɪlˈeɪi', 'Descartes': 'deɪkˈɑːɹt', 'levels live together': 'lˈɛvəlz lˈɪv təɡˈɛðɚ', 'live a full life': 'lˈɪv ɐ fˈʊl lˈaɪf', 'can exploit': 'kæn ɛksplˈɔɪt', 'Grunwald': 'ɡɹˈuːnwɔːld', 'Protestant Reformation': 'pɹˈɑːɾɪstənt ɹˌɛfɚmˈeɪʃən', 'Karim': 'kəɹˈiːm', 'groups increase each': 'ɡɹˈuːps ɪnkɹˈiːs ˈiːtʃ', 'often use crony': 'ˈɔfən jˈuːz kɹˈoʊni', 'gradually increase the': 'ɡɹˈædʒuːəli ɪnkɹˈiːs ðə', 'population decreases': 'pˌɑːpjʊlˈeɪʃən dᵻkɹˈiːsᵻz'})  # 2022 4월 고3(2022-04-g3)
TEXTFIX[:0] = [(r'\bMr\. Gradgrind', 'Mister Gradgrind')]  # 2022 4월 고3 33번

PRON.update({'Bernarr': 'bɚnˈɑːɹ', 'Physcultopathy': 'fˌɪzkəltˈɑːpəθi', 'Kung': 'kˈʊŋ', 'Dani': 'dˈɑːni', 'taro': 'tˈɑːɹoʊ', 'Trobriand': 'tɹˈoʊbɹiənd', 'stimulate sales and increase': 'stˈɪmjʊlˌeɪt sˈeɪlz ænd ɪnkɹˈiːs', 'Arne': 'ˈɑːɹnə', 'Dietrich': 'dˈiːtɹɪk', 'Burres': 'bˈɜːɹɪs', 'LIFO': 'lˈaɪfoʊ'})  # 2021 3월 고3(2021-03-g3)
TEXTFIX[:0] = [(r'\bF\. Yates', 'F Yates'), (r"\bSt\. John", 'Saint John'), (r'\bOctober 6, 1895', 'October sixth, 1895'), (r'!Kung\b', 'Kung'), (r'\bthe 100 m wearing', 'the one hundred meters wearing'), (r'\bMr\. Burres', 'Mister Burres'), (r'\bJeffrey A\. Rodgers', 'Jeffrey A Rodgers')]  # 2021 3월 고3

PRON.update({'ignore or discount information': 'ɪɡnˈɔːɹ ɔːɹ dɪskˈaʊnt ˌɪnfɚmˈeɪʃən', 'people use GPS': 'pˈiːpəl jˈuːz dʒˌiːpˌiːˈɛs', 'wide range of uses': 'wˈaɪd ɹˈeɪndʒ ʌv jˈuːsᵻz', 'Bombay': 'bɑːmbˈeɪ', 'Halas': 'hˈæləs', 'Waldemar': 'wˈɔːldəmˌɑːɹ', 'wildlife lives in fields': 'wˈaɪldlaɪf lˈɪvz ɪn fˈiːldz'})  # 2021 7월 고3(2021-07-g3)
TEXTFIX[:0] = [(r'\$42 billion a year', 'forty-two billion dollars a year'), (r'\bGeorge S\. Halas', 'George S Halas')]  # 2021 7월 고3 23·43-45번
PRON.update({'present scientists': 'pɹᵻzˈɛnt sˈaɪəntɪsts', 'Zátopek': 'zˈɑːtəpˌɛk', 'Zátopková': 'zˈɑːtəpkˌoʊvɑː', 'an aggregate': 'ɐn ˈæɡɹɪɡət', 'often live close by': 'ˈɔfən lˈɪv klˈoʊs bˈaɪ', 'from A to B': 'fɹʌm ˈeɪ tə bˈiː'})  # 2021 6월 고3(2021-06-g3)
TEXTFIX[:0] = [(r'\bservice\(s\)', 'services'), (r'\bSt\. Augustine', 'Saint Augustine')]  # 2021 6월 고3 32·39번
TEXTFIX[:0] = [(r'\(1898, 1986\)', '(eighteen ninety-eight to nineteen eighty-six)'), (r"\bSt\. Matthew", 'Saint Matthew')]  # 2021 9월 고3 26번

PRON.update({'Scientists use paradigms': 'sˈaɪəntɪsts jˈuːz pˈæɹədˌaɪmz', 'and increase production costs': 'ænd ɪnkɹˈiːs pɹədˈʌkʃən kˈɔsts', 'Piero': 'pjˈɛɹoʊ', 'Francesca': 'fɹæntʃˈɛskə', 'Urbino': 'ʊɹbˈiːnoʊ', 'Fermignano': 'fˌɛɹmɪnjˈɑːnoʊ', 'Elinor': 'ˈɛlɪnɔːɹ', 'subsuming': 'səbsˈuːmɪŋ', 'taekwondo': 'tˌaɪkwˈɑːndoʊ'})  # 2022학년도 수능(suneung-2021-11)
TEXTFIX[:0] = [(r"^Scientists 'use' ", 'Scientists use '), (r'\bPope Julius II\'s', "Pope Julius the Second's"), (r'\bApril 11, 1514', 'April eleventh, 1514'), (r'\bSt\. Peter\b', 'Saint Peter'), (r"'causal/mechanical'", "'causal, mechanical'")]  # 2022학년도 수능 23·26·40번

PRON.update({'extract jammed': 'ɪkstɹˈækt dʒˈæmd', 'trainees': 'tɹeɪnˈiːz', 'A F Jones': 'ˈeɪ ˈɛf dʒˈoʊnz', 'appendectomy': 'ˌæpəndˈɛktəmi', 'routinely frequent': 'ɹuːtˈiːnli fɹiːkwˈɛnt', 'demonstrable': 'dᵻmˈɑːnstɹəbəl'})  # 2019 3월 고3(2019-03-g3)
TEXTFIX[:0] = [(r'\bMay 10, 2019\b', 'May tenth, twenty nineteen'), (r'\ba US \$100 loan', 'a one hundred U S dollar loan')]  # 2019 3월 고3 18·25번

def main(paths):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(*ensure_models())
    for path in paths:
        src = open(path, encoding='utf8').read()
        sents = sentences(src)
        tmp, datas = tempfile.mkdtemp(), []
        for i, s in enumerate(sents):
            text = clean(s)
            for a_, b_ in TEXTFIX:
                text = re.sub(a_, b_, text)
            fix = [w for w in PRON if re.search(r"(?<![\w'])" + re.escape(w) + r"(?![\w'])", text)]
            if fix:
                ph = k.tokenizer.phonemize(text, 'en-us')
                for w in sorted(fix, key=len, reverse=True):
                    old = k.tokenizer.phonemize(w, 'en-us')
                    core = re.escape(old[:-1]) + '[əɚ]' if old.endswith('ə') else re.escape(old)
                    pat = r'(?<![^\s,.;:!?"()—])' + core + r'ɹ?(?![^\s,.;:!?"()—])'
                    if not re.search(pat, ph) and PRON[w] in ph: continue  # 문맥에서 이미 바르게 읽음
                    assert re.search(pat, ph), (w, old, ph)
                    ph = re.sub(pat, PRON[w], ph)
                a, sr = k.create(ph, voice=VOICE, speed=SPEED, lang='en-us', is_phonemes=True)
            else:
                a, sr = k.create(text, voice=VOICE, speed=SPEED, lang='en-us')
            wav, mp3 = os.path.join(tmp, 'a.wav'), os.path.join(tmp, 'a.mp3')
            sf.write(wav, a, sr)
            trim = 'silenceremove=start_periods=1:start_threshold=-45dB'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af',
                            f'{trim},areverse,{trim},areverse,apad=pad_dur=0.15',
                            '-ac', '1', '-ar', '24000', '-b:a', '40k', mp3], check=True)
            b = open(mp3, 'rb').read()
            datas.append('data:audio/mpeg;base64,' + base64.b64encode(b).decode())
            print(f'  {i+1:>2}. {len(a)/sr:4.1f}s {len(b)//1024:3d}KB  {text[:60]}')
        body = 'var SAUDIO = [\n' + ',\n'.join(f'  "{d}"' for d in datas) + '\n];'
        if 'SAUDIO:START' in src:
            src = re.sub(r'(/\* ==== SAUDIO:START ==== \*/\n)[\s\S]*?(\n/\* ==== SAUDIO:END ==== \*/)',
                         lambda m: m.group(1) + body + m.group(2), src)
        else:
            end = '/* ==== AUDIO:END ==== */'
            assert src.count(end) == 1
            src = src.replace(end, end + '\n' + BLOCK.format(body))
        open(path, 'w', encoding='utf8').write(src)
        print(f'{path}: 문장 {len(datas)}개, 페이지 {len(src.encode()) // 1024}KB')

PRON.update({'and the body conflict': 'ænd ðə bˈɑːdi kənflˈɪkt', 'negative affect': 'nˈɛɡətˌɪv ˈæfɛkt', "Wernicke's": 'vˈɛɹnɪkəz', 'studies read familiar': 'stˈʌdiz ɹˈɛd fəmˈɪlɪɹ', 'coordinate movement': 'koʊˈɔːɹdᵻnˌeɪt mˈuːvmənt', 'nomads use cloud': 'nˈoʊmædz jˈuːz klˈaʊd', 'bacterium uses': 'bæktˈɪɹiəm jˈuːzᵻz', 'another records': 'ɐnˈʌðɚ ɹᵻkˈɔːɹdz', 'then decreases': 'ðˈɛn dᵻkɹˈiːsᵻz', 'content increases': 'kˈɑːntɛnt ɪnkɹˈiːsᵻz'})  # 2020 4월 고3(2020-04-g3)
TEXTFIX[:0] = [(r'\bDaniel H\. Burnham', 'Daniel H Burnham'), (r'\bWilliam L\. Jenney', 'William L Jenney'), (r"'A-B-A'", 'A, B, A'), (r"'I-IV-V-I'", 'one, four, five, one'), (r'form\(ula\)s', 'formulas'), (r'\bretailer/processor\b', 'retailer or processor'), (r'\b10, 20 metres', 'ten to twenty metres'), (r'\b200, 1,000 metres', 'two hundred to one thousand metres')]  # 2020 4월 고3 26·34·38·41-42번

PRON.update({'Mlabri': 'məlˈɑːbɹi', 'Nagyszentmiklos': 'nˈɑːdʒsɛntmˌɪkloʊʃ', 'Dohnányi': 'dˈoʊnɑːnji', 'Ernö': 'ˈɛɹnoʊ', 'Kodály': 'kˈoʊdaɪ', 'Meijaard': 'mˈeɪjɑːɹd', 'Wittgensteinian': 'vˈɪtɡənʃtˌaɪniən', 'spearthrower': 'spˈɪɹθɹoʊɚ', 'atlatl': 'ˈætlˌætəl', 'clarinetist': 'klˌæɹɪnˈɛtɪst', "abandoner's": 'ɐbˈændənɚz', 'on Sumatra estimate': 'ˌɔn suːmˈɑːtɹə ˈɛstᵻmˌeɪt', 'live on Borneo': 'lˈɪv ˌɔn bˈɔːɹnɪˌoʊ'})  # 2020 7월 고3(2020-07-g3)
TEXTFIX[:0] = [(r"\bnineteen eighties and '90s|\b1980s and '90s", 'nineteen eighties and nineties'), (r'\bMt\. Hood', 'Mount Hood')]  # 2020 7월 고3 37·43-45번

PRON.update({'bureaucratized': 'bjʊɹˈɑːkɹɐtˌaɪzd', 'prepare and present their': 'pɹɪpˈɛɹ ænd pɹɪzˈɛnt ðɛɹ', 'Jakobson': 'jˈɑːkəbsən', 'Louise': 'luːˈiːz', "Louise's": 'luːˈiːzᵻz'})  # 2020 10월 고3(2020-10-g3)
TEXTFIX[:0] = [(r'\betc\.,', 'et cetera,'), (r'\b1/1000 of a second', 'one one-thousandth of a second'), (r'\b50-80 children ages 5-8 years', '50 to 80 children ages 5 to 8 years'), (r"\bartist/performer's", "artist or performer's"), (r"'adopting out-of-sync identities'", 'adopting out-of-sync identities')]  # 2020 10월 고3 18·33·35·41-42번

# 2021학년도 9월 모의평가(2020-09-g3)
PRON.update({'Brunel': 'bɹuːnˈɛl', "Brunel's": 'bɹuːnˈɛlz', 'Reiner': 'ɹˈaɪnɚ', "Reiner's": 'ɹˈaɪnɚz', 'alumni': 'ɐlˈʌmnaɪ', 'archival': 'ɑːɹkˈaɪvəl', 'who live there': 'hˌuː lˈɪv ðˈɛɹ', 'rebound effect': 'ɹˈiːbaʊnd ɪfˈɛkt', 'is compounded': 'ɪz kəmpˈaʊndᵻd'})
TEXTFIX[:0] = [(r'\(1769(?:—|–|-|, )\s*1849\)', '(seventeen sixty-nine to eighteen forty-nine)'), (r'\b25 March 1843', 'the twenty-fifth of March, eighteen forty-three'), (r'\bB\.C\.E\.,', 'B C E,'), (r'share\[d\]', 'shared'), (r'\bthe 2020 Caroline', 'the twenty twenty Caroline'), (r'\bMr\. Anderson', 'Mister Anderson')]
PRON.update({'Hyneman': 'hˈaɪnəmən', 'malleable': 'mˈæliəbəl', 'decrease population': 'dᵻkɹˈiːs pˌɑːpjʊlˈeɪʃən', "Clausewitz's": 'klˈaʊzəvˌɪtsᵻz', 'Clausewitz': 'klˈaʊzəvˌɪts', 'Strathern': 'stɹəθˈɜːn', 'cuneiform': 'kjˈuːnɪfˌɔːɹm'})  # 2021학년도 수능(suneung-2020-12)
TEXTFIX[:0] = [(r'\bUruk-period\b', 'Uruk period')]  # 2021학년도 수능 31번

PRON.update({'read the letter thoroughly': 'ɹˈɛd ðə lˈɛɾɚ θˈʌɹoʊli', 'nature present great': 'nˈeɪtʃɚ pɹɪzˈɛnt ɡɹˈeɪt', 'negatively impacts health and increases': 'nˈɛɡətˌɪvli ɪmpˈækts hˈɛlθ ænd ɪnkɹˈiːsᵻz', 'mentally replay': 'mˈɛntəli ɹiːplˈeɪ', 'Thibodeau': 'tˈɪbədˌoʊ', 'Cosmides': 'kɑːzmˈiːdiːz'})  # 2020 6월 고3 모의평가(2020-06-g3)

PRON.update({'even use it': 'ˈiːvən jˈuːz ɪt', 'scientists attribute': 'sˈaɪəntɪsts ɐtɹˈɪbjuːt', 'chessboard permits': 'tʃˈɛsbɔːɹd pɚmˈɪts'})  # 2019 7월 고3(2019-07-g3)
TEXTFIX[:0] = [(r'\b1980-81 season', 'nineteen eighty to eighty-one season'), (r'\b76ers\b', 'Seventy Sixers')]  # 2019 7월 고3 40번
PRON.update({'Brno': 'bˈɜːnoʊ', 'weight but uses': 'wˈeɪt bˌʌt jˈuːzᵻz', 'increase the probability': 'ɪnkɹˈiːs ðə pɹˌɑːbəbˈɪlᵻɾi', 'no abstracts': 'nˈoʊ ˈæbstɹækts', 'fynbos': 'fˈeɪnbɑːs', 'comfortably live with': 'kˈʌmftəbli lˈɪv wɪð', 'colorem': 'kəlˈɔːɹəm', 'celare': 'keɪlˈɑːɹeɪ', 'Grace read it': 'ɡɹˈeɪs ɹˈɛd ɪt'})  # 2019 10월 고3(2019-10-g3)
TEXTFIX[:0] = [(r'\bonly 1/50 of', 'only one fiftieth of'), (r'\bup to 1/5 of', 'up to one fifth of'), (r'\baround 3/4 of', 'around three quarters of'), (r'\betc\. unproblematic', 'et cetera unproblematic'), (r'\b8 × 10-inch', 'eight by ten inch'), (r'\bOctober 8th\b', 'October eighth'), (r"'(colorem|celare)'", r'\1')]  # 2019 10월 고3(2019-10-g3)

# 2019 4월 고3(2019-04-g3)
PRON.update({'during which you read': 'dˈʊɹɹɪŋ wˌɪtʃ juː ɹˈɛd', 'Vegetarians use': 'vˌɛdʒɪtˈɛɹiənz jˈuːz', 'brain size increases': 'bɹˈeɪn sˈaɪz ɪŋkɹˈiːsᵻz', 'Engstler-Schooler': 'ˈɛŋstlɚ skˈuːlɚ', 'produced refuse': 'pɹədˈuːst ɹˈɛfjuːs', 'Turgenev': 'tʊɹɡˈeɪnjɛf'})
TEXTFIX[:0] = [(r'\be\.g\.,', 'for example,'), (r'\bSt\. Petersburg', 'Saint Petersburg'), (r'\bD\.C\.,', 'D C,'), (r'\bmid-1850s', 'mid eighteen fifties'), (r'\b1\.5kg', '1.5 kilograms')]

# 2020학년도 수능(suneung-2019-11)
PRON.update({'Vuenna': 'vuːˈɛnə', 'Alsace': 'ælsˈæs', 'improvisatory': 'ɪmpɹˈɑːvɪzətˌɔːɹi', 'anthropomorphism': 'ˌænθɹəpəmˈɔːɹfɪzəm', 'totemism': 'tˈoʊɾəmˌɪzəm', 'Claude Lévi-Strauss': 'klˈoʊd lˈeɪvi stɹˈaʊs', 'Jean Piaget': 'ʒˈɑːn pjɑːʒˈeɪ', 'Eduard': 'ˈɛdwɑːɹd', 'Hanslick': 'hˈɑːnslɪk', 'shakuhachi': 'ʃˌɑːkuːhˈɑːtʃi', 'sanjo': 'sˈɑːndʒoʊ', 'biodiversity-invasibility': 'bˌaɪoʊdaɪvˈɜːsᵻɾi ɪnvˌeɪzəbˈɪlᵻɾi', 'diversity and invasibility': 'daɪvˈɜːsᵻɾi ænd ɪnvˌeɪzəbˈɪlᵻɾi', 'its advocates': 'ɪts ˈædvəkəts', 'estimate the time': 'ˈɛstᵻmˌeɪt ðə tˈaɪm', 'than present': 'ðɐn pɹɪzˈɛnt', 'to present-day': 'tə pɹˈɛzəntdˈeɪ', 'evolved elaborate': 'ɪvˈɑːlvd ᵻlˈæbɚɹət', 'solely uses': 'sˈoʊlli jˈuːzᵻz'})
TEXTFIX[:0] = [(r"'(anthropomorphism|totemism|more|versus|through|shakuhachi|sanjo)'", r'\1'), (r'\bmid-1950s', 'mid nineteen fifties')]  # 2020학년도 수능 23·29·33·34·37번
# 2020학년도 6월 모의평가(2019-06-g3)
PRON.update({'McLuhan': 'məklˈuːən', 'Baldassare': 'bˌɑːldəsˈɑːɹeɪ', 'Castiglione': 'kˌæstiːljˈoʊneɪ', 'Galateo': 'ɡˌæləteɪˈoʊ', 'Monsignor': 'mɑːnsˈiːnjɚ', 'Balinese': 'bˌɑːlɪnˈiːz', 'Kermode': 'kɚmˈoʊdi', 'many thinkers use it': 'mˈɛni θˈɪŋkɚz jˈuːz ɪt', "Plato's": 'plˈeɪɾoʊz'})
TEXTFIX[:0] = [(r'\b714-3127-1004', 'seven one four, three one two seven, one zero zero four'), (r'\bJuly 20 to August 3, 2019', 'July twentieth to August third, twenty nineteen')]

# 2018 3월 고3(2018-03-g3)
PRON.update({'skin green and increase their': 'skˈɪn ɡɹˈiːn ænd ɪnkɹˈiːs ðɛɹ'})
TEXTFIX[:0] = [(r'\bDr\. Davis', 'Doctor Davis'), (r'\bwww\.edall\.edu', 'W W W dot Ed All dot E D U'), (r'\(WHO\)', '(W H O)'), (r'\$1 million a year', 'one million dollars a year'), (r'\$15 million a year', 'fifteen million dollars a year'), (r'\b5,000 m,', '5000 meters,')]

# 2019학년도 6월 모의평가(2018-06-g3)
PRON.update({'construct the concealed': 'kənstɹˈʌkt ðə kənsˈiːld', 'Georg Lukács': 'ɡˈeɪɔːɹɡ lˈuːkɑːtʃ', 'Bizet': 'biːzˈeɪ', 'operatic excerpts': 'ˌɑːpɚɹˈæɾɪk ˈɛksɜːpts', 'Verdi': 'vˈɛɹdi', 'Wagner': 'vˈɑːɡnɚ'})
TEXTFIX[:0] = [(r'\bJ\. S\. Bach', 'J S Bach'), (r'\ball this might have on', 'all this mite have on')]

PRON.update({'Mihaly': 'mˈiːhaɪ', 'Csikszentmihalyi': 'tʃˈiːksɛntmiːhˌaɪ', "Csikszentmihalyi's": 'tʃˈiːksɛntmiːhˌaɪz', 'Ghiberti': 'ɡiːbˈɛɹɾi', 'orbitofrontal': 'ˌɔːɹbɪɾoʊfɹˈʌntəl', 'surrounding temperature increases': 'sɚɹˈaʊndɪŋ tˈɛmpɹɪtʃɚɹ ɪnkɹˈiːsᵻz', 'in the hive decreases': 'ɪnðə hˈaɪv dᵻkɹˈiːsᵻz', 'which decreases the amount': 'wˌɪtʃ dᵻkɹˈiːsᵻz ðɪ ɐmˈaʊnt', 'animals decrease their': 'ˈænɪməlz dᵻkɹˈiːs ðɛɹ', 'heat and increase': 'hˈiːt ænd ɪnkɹˈiːs', 'sub-Saharan': 'sˌʌbsəhˈæɹən', 'Yutang': 'jˈuːtˈɑːŋ', 'Vaterland': 'fˈɑːtɚlˌɑːnt', 'Pfannkuchen': 'fˈɑːnkuːkən', 'Stollen': 'ʃtˈɔːlən', 'systematically recall': 'sˌɪstəmˈæɾɪkli ɹᵻkˈɔːl'})  # 2018 9월 고3(2018-09-g3)
TEXTFIX[:0] = [(r'from \$1\.65 to \$150 a bottle', 'from one dollar and sixty-five cents to one hundred and fifty dollars a bottle'), (r'\b2009, 2010\b', '2009 to 2010')]  # 2018 9월 고3 22·38번

# 2017 3월 고1(2017-03-g1)
PRON.update({'Faced with the': 'fˈeɪst wɪð ðə', 'Vogel': 'vˈoʊɡəl', "Vogel's": 'vˈoʊɡəlz', 'can really use': 'kæn ɹˈiəli jˈuːz'})
TEXTFIX[:0] = [(r'\bMrs\. Coling', 'Missus Coling'), (r'\bthe ages of 30-36', 'the ages of thirty to thirty-six'), (r'\b20-25 cm long', 'twenty to twenty-five centimeters long'), (r'\b45 cm\b', 'forty-five centimeters'), (r'\b1\.5 kg\b', 'one point five kilograms'), (r'\bFred Wagner', 'Fred Waggner'), (r'\bIn the U\.S\. and', 'In the U S and')]
# 2017 9월 고1(2017-09-g1)
PRON.update({'pause and use it': 'pˈɔːz ænd jˈuːz ɪt', 'underestimate the old': 'ˌʌndɚɹˈɛstᵻmˌeɪt ðɪ ˈoʊld', 'overestimate the new': 'ˌoʊvɚɹˈɛstᵻmˌeɪt ðə nˈuː', 'Use a plastic pen': 'jˈuːz ɐ plˈæstɪk pˈɛn', 'estimate the steepness': 'ˈɛstᵻmˌeɪt ðə stˈiːpnəs', 'Kenge': 'kˈɛŋɡə', 'Thales': 'θˈeɪliːz', 'Miletus': 'maɪlˈiːɾəs'})

# 2017 6월 고1(2017-06-g1) 25·37·41-42번
PRON.update({'reawaken': 'ɹˌiːəwˈeɪkən', 'Nauru': 'nɑːˈuːɹuː', 'Nauruan': 'nɑːˈuːɹuːən', 'they often conflict': 'ðeɪ ˈɔfən kənflˈɪkt', 'in A D fifteen': 'ɪn ˌeɪdˈiː fˈɪftiːn'})
TEXTFIX[:0] = [(r'\bin AD 1500\b', 'in A D fifteen hundred'), (r'\b221 BC\b', 'two twenty-one B C')]

# 2017 11월 고1(2017-11-g1)
PRON.update({'Ohmae': 'ˈoʊmaɪ', 'Inglis': 'ˈɪŋɡəlz', 'Salovey': 'sˈæləvˌeɪ', 'Kaldi': 'kˈɑːldi', 'Kazakhstan': 'kˌæzækstˈæn', 'goatherd': 'ɡˈoʊthˌɜːd', 'Angela read her': 'ˈændʒələ ɹˈɛd hɜː', 'she read a bit': 'ʃiː ɹˈɛd ɐ bˈɪt', 'money and increase sales': 'mˈʌni ænd ɪnkɹˈiːs sˈeɪlz'})
TEXTFIX[:0] = [(r'\b900 BC, 300 AD, and 800 AD', 'nine hundred B C, three hundred A D, and eight hundred A D'), (r'\b17 × 24', 'seventeen times twenty-four'), (r'Stonehenge, etc\.', 'Stonehenge, et cetera.')]  # 2017 11월 고1 22·39·43-45번

# 2017 3월 고2(2017-03-g2)
PRON.update({'underestimate their': 'ˌʌndɚɹˈɛstᵻmˌeɪt ðɛɹ', 'satisfaction increases': 'sˌæɾɪsfˈækʃən ɪnkɹˈiːsᵻz', 'Taglia': 'tˈɑːljə', 'Muniz': 'muːnˈiːz', 'that live close': 'ðæt lˈɪv klˈoʊs'})
TEXTFIX[:0] = [(r'\bPope Paul VI,', 'Pope Paul the Sixth,')]

# 2017 6월 고2(2017-06-g2) 19·21·27·37·43-45번
PRON.update({'that increase memorization': 'ðæt ɪnkɹˈiːs mˌɛmɚɹᵻzˈeɪʃən', 'GHGEs': 'dʒˌiːˌeɪtʃdʒˌiːˈiːz', 'minilivestock': 'mˌɪnilˈaɪvstɑːk', 'use minimal land': 'jˈuːz mˈɪnɪməl lˈænd', 'Xia': 'ʃiˈɑː', 'Gui': 'ɡwˈeɪ', 'Ningzong': 'nˈɪŋzˈɔːŋ', 'Lizong': 'lˈiːzˈɔːŋ', 'Ma Yuan': 'mˈɑː juˈɑːn', 'Ma-Xia': 'mˈɑː ʃiˈɑː', 'Azim': 'ɑːzˈiːm', 'Wantagh': 'wˈɑːntɔː'})

# 2017 9월 고2(2017-09-g2)
PRON.update({'your schedule permits': 'jʊɹ skˈɛdʒuːl pɚmˈɪts', 'Alexander read the letter': 'ˌælɪɡzˈændɚ ɹˈɛd ðə lˈɛɾɚ', 'Hawaiian language uses': 'həwˈaɪən lˈæŋɡwɪdʒ jˈuːzᵻz', 'bus drivers use': 'bˈʌs dɹˈaɪvɚz jˈuːz', 'regularly use your': 'ɹˈɛɡjʊlɚli jˈuːz jʊɹ', 'a sound or use sign': 'ɐ sˈaʊnd ɔːɹ jˈuːz sˈaɪn', 'Ole Bull': 'ˈoʊlə bˈʊl', 'Bergen': 'bˈɜːɡən', "Bergen's": 'bˈɜːɡənz', 'Jinghpaw': 'dʒˈɪŋpɔː', 'AVs': 'ˌeɪvˈiːz', 'door-close': 'dˈɔːɹklˈoʊz', 'Dürer': 'dˈʊɹɚ', 'Nnng': 'ˈʌnːŋ'})
TEXTFIX[:0] = [(r'\b714-456-7932\b', 'seven one four, four five six, seven nine three two'), (r'radiation, etc\.', 'radiation, et cetera.'), (r'a \$25 gift card', 'a twenty-five dollar gift card'), (r'value was \$0', 'value was zero dollars'), (r'\bNnnnnnnggg\b', 'Nnng'), (r'\bof U\.S\. residents', 'of U S residents')]

# 2017 11월 고2(2017-11-g2) 18·25·28·31~33·36~38·41-42번
PRON.update({'Buchaechum': 'bˈuːtʃˌɛtʃuːm', 'for them increases': 'fɔːɹ ðˌɛm ɪnkɹˈiːsᵻz', 'use their own style': 'jˈuːz ðɛɹ ˈoʊn stˈaɪl', 'present themselves': 'pɹɪzˈɛnt ðɛmsˈɛlvz', 'Ilissos': 'ɪlˈɪsɑːs', 'that replayed': 'ðæt ɹᵻplˈeɪd', 'at three A M': 'æt θɹˈiː ˈeɪ ˈɛm'})
TEXTFIX[:0] = [(r'\bDr\. R\. V\. Jones', 'Doctor R V Jones'), (r'\b4,?000 B\.C\. in', 'four thousand B C in'), (r'\b3 a\.m\.', 'three A M'), (r'\bhear/feel\b', 'hear or feel'), (r'\b20/80\b', 'twenty eighty')]

if __name__ == '__main__':
    main(sys.argv[1:])
