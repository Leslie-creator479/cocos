"""단어 정리(vocab)의 단어마다 발음 MP3를 만들어 index.html의 AUDIO 블록에 넣는다.
사용법: python3 build_audio.py 경로/index.html
준비물: pip install --break-system-packages kokoro-onnx soundfile / ffmpeg
        MODEL_DIR에 kokoro-v1.0.int8.onnx, voices-v1.0.bin (없으면 GitHub에서 받음)
"""
import base64, json, os, re, subprocess, sys, tempfile, urllib.request

MODEL_DIR = os.environ.get('KOKORO_DIR', '/home/claude/.kokoro')
BASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
FILES = {'kokoro-v1.0.int8.onnx': 'model', 'voices-v1.0.bin': 'voices'}
VOICE, SPEED = 'af_heart', 0.9
# 단어 발음 고침(철자는 같고 발음이 다른 말 등): 단어 -> 발음기호
WPRON = {'evocation': 'ˌɛvəkˈeɪʃən', 'commandeer': 'kˌɑːməndˈɪɹ', 'rebel': 'ɹᵻbˈɛl', 'permit': 'pɚmˈɪt', 'live out': 'lˈɪv ˈaʊt', 'live and let live': 'lˈɪv ænd lˈɛt lˈɪv', 'overestimate': 'ˌoʊvɚɹˈɛstᵻmˌeɪt', 'attribution': 'ˌætɹᵻbjˈuːʃən', 'doctorate degree': 'dˈɑːktəɹət dᵻɡɹˈiː', 'implement': 'ˈɪmplᵻmˌɛnt', 'separate': 'sˈɛpɚɹˌeɪt', 'graduate': 'ɡɹˈædʒuːˌeɪt', 'live off': 'lˈɪv ˈɔf', 'trainee': 'tɹeɪnˈiː', 'threatened': 'θɹˈɛtənd', 'heterogeneity': 'hˌɛɾɚɹoʊdʒənˈiːəɾi', 'doctorate': 'dˈɑːktəɹət', 'excuse': 'ɛkskjˈuːz', 'present A with B': 'pɹᵻzˈɛnt ˈeɪ wɪð bˈiː', 'predetermination': 'pɹˌiːdɪtˌɜːmᵻnˈeɪʃən', 'recall': 'ɹᵻkˈɔːl', 'update': 'ʌpdˈeɪt', 'buffet': 'bəfˈeɪ', 'innate': 'ɪnˈeɪt', 'retell': 'ɹˌiːtˈɛl', 'increase': 'ɪnkɹˈiːs', 'close-up': 'klˈoʊsˌʌp', 'threaten': 'θɹˈɛtən', 'biota': 'baɪˈoʊɾə', 'coordinate': 'koʊˈɔːɹdᵻnˌeɪt', 'tear open': 'tˈɛɹ ˈoʊpən', 'recency': 'ɹˈiːsənsi', 'conduct': 'kəndˈʌkt', 'record': 'ɹᵻkˈɔːɹd', 'exploit': 'ɛksplˈɔɪt', 'live through': 'lˈɪv θɹˈuː', 'fresh produce': 'fɹˈɛʃ pɹˈɑːduːs', 'graduate from': 'ɡɹˈædʒuːˌeɪt fɹʌm', 'ethos': 'ˈiːθɑːs', 'interrupt': 'ˌɪntɚɹˈʌpt', 'suspect': 'səspˈɛkt', 'protest': 'pɹətˈɛst', 'underestimate': 'ˌʌndɚɹˈɛstᵻmˌeɪt', 'impact': 'ɪmpˈækt', 'use up': 'jˈuːz ˈʌp', 'distribute': 'dɪstɹˈɪbjuːt', 'reciprocity': 'ɹˌɛsᵻpɹˈɑːsᵻɾi', 'live with': 'lˈɪv wˈɪð', 'construct': 'kənstɹˈʌkt', 'conduct an experiment': 'kəndˈʌkt ɐn ɛkspˈɛɹɪmənt', 'turn lead into gold': 'tˈɜːn lˈɛd ˌɪntʊ ɡˈoʊld', 'sociability': 'sˌoʊʃəbˈɪlᵻɾi', 'nonnegotiable': 'nˌɑːnnᵻɡˈoʊʃəbəl', 'present oneself': 'pɹɪzˈɛnt wʌnsˈɛlf', 'insert a word': 'ɪnsˈɜːt ɐ wˈɜːd', 'extract the data': 'ɛkstɹˈækt ðə dˈeɪɾə', 'deliberate about': 'dᵻlˈɪbɚɹˌeɪt ɐbˈaʊt', 'kinesthetic': 'kˌɪnəsθˈɛɾɪk', 'innately': 'ɪnˈeɪtli', 'overestimate': 'ˌoʊvɚɹˈɛstᵻmˌeɪt', 'trivet': 'tɹˈɪvɪt'}
WPRON.update({'affix': 'ˈæfɪks', 'bring to a close': 'bɹˈɪŋ tʊ ɐ klˈoʊz', 'implant': 'ɪmplˈænt', 'abstract away from': 'æbstɹˈækt ɐwˈeɪ fɹʌm', 'transplant': 'tɹˈænsplænt', 'pastiche': 'pæstˈiːʃ', 'imagistic': 'ˌɪmɪdʒˈɪstɪk'})  # 2026 3월 고3
WPRON.update({'innocuous': 'ɪnˈɑːkjuːəs', 'preprogrammed': 'pɹˌiːpɹˈoʊɡɹæmd', 'conflict with': 'kənflˈɪkt wɪð'})  # 2026 6월·9월 고3
WPRON.update({'sclera': 'sklˈɛɹə', 'subtend': 'səbtˈɛnd'})  # 2025 3월 고3
WPRON.update({'ecotourist': 'ˈiːkoʊtˌʊɹɹɪst', 'addressee': 'ˌædɹɛsˈiː'})  # 2025 7월 고3
WPRON.update({'neuropathway': 'nˈʊɹoʊpˌæθweɪ', 'similitude': 'sᵻmˈɪlɪtˌuːd'})  # 2024 10월 고3
WPRON.update({'overemphasis': 'ˌoʊvɚɹˈɛmfəsɪs'})  # 2023 3월 고3
WPRON.update({'perfumer': 'pɚfjˈuːmɚ'})  # 2023 10월 고3
WPRON.update({'pedagogy': 'pˈɛdəɡˌoʊdʒi', 'primer': 'pɹˈɪmɚ'})  # 2022 3월 고3
WPRON.update({'percept': 'pˈɜːsɛpt', 'integrative': 'ˈɪntəɡɹˌeɪɾɪv'})  # 2024학년도 6월 모의평가(2023-06-g3)
WPRON.update({'bow': 'bˈaʊ', 'threaten to': 'θɹˈɛtən tuː', 'Protestant Reformation': 'pɹˈɑːɾɪstənt ɹˌɛfɚmˈeɪʃən'})  # 2022 4월 고3 (bow는 동사 ‘허리 굽혀 인사하다’)
WPRON.update({'couturier': 'kuːtˈʊɹieɪ', 'resprouting': 'ɹiːspɹˈaʊɾɪŋ', 'reseeding': 'ɹiːsˈiːdɪŋ', 'reseed': 'ɹiːsˈiːd', 'resprout': 'ɹiːspɹˈaʊt'})  # 2022 9월 고3
WPRON.update({'denature': 'diːnˈeɪtʃɚ', 'replay': 'ɹiːplˈeɪ', 'habituated': 'həbˈɪtʃuːˌeɪɾᵻd'})  # 2021 3월 고3(2021-03-g3)

WPRON.update({'object to': 'əbdʒˈɛkt tuː', 'cuneiform': 'kjˈuːnɪfˌɔːɹm', 'ideographic': 'ˌɪdioʊɡɹˈæfɪk', 'fungi': 'fˈʌŋɡaɪ', 'updraft': 'ˈʌpdɹˌæft', 'present': 'pɹɪzˈɛnt'})  # 2021 4월 고3(2021-04-g3)

WPRON.update({'subsume': 'səbsˈuːm', 'decreased': 'dᵻkɹˈiːst', 'retrain': 'ɹiːtɹˈeɪn', 'conduct': 'kəndˈʌkt', 'construct': 'kənstɹˈʌkt'})  # 2022학년도 수능(suneung-2021-11)
WPRON.update({'honorary doctorate': 'ˈɑːnɚɹˌɛɹi dˈɑːktəɹət', 'par excellence': 'pˌɑːɹ ˌɛksəlˈɑːns', 'contrast with': 'kəntɹˈæst wɪð'})  # 2020 3월 고3(2020-03-g3)
WPRON.update({'bureaucratize': 'bjʊɹˈɑːkɹɐtˌaɪz'})  # 2020 10월 고3(2020-10-g3)
WPRON.update({'rebound': 'ɹˈiːbaʊnd', 'alumni': 'ɐlˈʌmnaɪ', 'archival': 'ɑːɹkˈaɪvəl', 'rebound effect': 'ɹˈiːbaʊnd ɪfˈɛkt'})  # 2021학년도 9월 모의평가(2020-09-g3)

WPRON.update({'repercussion': 'ɹˌiːpɚkˈʌʃən'})  # 2021학년도 수능(suneung-2020-12)
WPRON.update({'retrace': 'ɹiːtɹˈeɪs', 'fragmentary': 'fɹˈæɡməntˌɛɹi', 'security personnel': 'sᵻkjˈʊɹᵻɾi pˌɜːsənˈɛl', 'curvilinear': 'kˌɜːvəlˈɪniɚ'})  # 2020 6월 고3 모의평가(2020-06-g3)
WPRON.update({'misattribute': 'mˌɪsətɹˈɪbjuːt'})  # 2019 4월 고3(2019-04-g3)

WPRON.update({'appendectomy': 'ˌæpəndˈɛktəmi', 'demonstrable': 'dᵻmˈɑːnstɹəbəl'})  # 2019 3월 고3(2019-03-g3)
WPRON.update({'attribute': 'ɐtɹˈɪbjuːt', 'relate A to B': 'ɹᵻlˈeɪt ˈeɪ tə bˈiː', 'blame A on B': 'blˈeɪm ˈeɪ ˌɔn bˈiː', 'think of A as B': 'θˈɪŋk ʌv ˈeɪ æz bˈiː'})  # 2019 7월 고3(2019-07-g3)
WPRON.update({'separate out': 'sˈɛpɚɹˌeɪt ˈaʊt', 'clear A of B': 'klˈɪɹ ˈeɪ ʌv bˈiː'})  # 2019 10월 고3(2019-10-g3)
WPRON.update({'improvisatory': 'ɪmpɹˈɑːvɪzətˌɔːɹi'})  # 2020학년도 수능(suneung-2019-11)

WPRON.update({'imprint': 'ˈɪmpɹɪnt', 'barometric pressure': 'bˌæɹəmˈɛtɹɪk pɹˈɛʃɚ', 'not so much A as B': 'nˌɑːt sˌoʊ mˈʌtʃ ˈeɪ æz bˈiː', 'estimate': 'ˈɛstᵻmˌeɪt'})  # 2020학년도 9월 모의평가(2019-09-g3)

WPRON.update({'extract': 'ɛkstɹˈækt', 'innovative': 'ˈɪnəvˌeɪɾɪv'})  # 2020학년도 6월 모의평가(2019-06-g3)
WPRON.update({'reactivity': 'ɹˌiːæktˈɪvᵻɾi', 'upfront': 'ˌʌpfɹˈʌnt', 'live on': 'lˈɪv ˈɔn', 'monumentality': 'mˌɑːnjəmɛntˈælᵻɾi', 'open-mouthed': 'ˈoʊpən mˈaʊðd'})  # 2019학년도 수능(suneung-2018-11)

WPRON.update({'excerpt': 'ˈɛksɜːpt', 'moderate': 'mˈɑːdɚɹˌeɪt', 'insult': 'ɪnsˈʌlt'})  # 2019학년도 6월 모의평가(2018-06-g3)

WPRON.update({'subsidiary': 'səbsˈɪdiˌɛɹi', 'Paleolithic': 'pˌeɪliəlˈɪθɪk'})  # 2018 4월 고3(2018-04-g3)
WPRON.update({'compresses': 'kˈɑːmpɹɛsᵻz', 'conduct oneself': 'kəndˈʌkt wʌnsˈɛlf', 'keep A from doing': 'kˈiːp ˈeɪ fɹʌm dˈuːɪŋ', 'prevent A from doing': 'pɹɪvˈɛnt ˈeɪ fɹʌm dˈuːɪŋ', 'associate A with B': 'ɐsˈoʊʃieɪt ˈeɪ wɪð bˈiː', 'deprive A of B': 'dᵻpɹˈaɪv ˈeɪ ʌv bˈiː'})  # 2018 10월 고3(2018-10-g3)

WPRON.update({'decrease': 'dᵻkɹˈiːs'})  # 2017 9월 고1(2017-09-g1), 동사

WPRON.update({'converse': 'kənvˈɜːs', 'transfer': 'tɹænsfˈɜː', 'Kazakhstan': 'kˌæzækstˈæn', 'goatherd': 'ɡˈoʊthˌɜːd'})  # 2017 11월 고1(2017-11-g1)

WPRON.update({'contract': 'kəntɹˈækt', 'compound': 'kəmpˈaʊnd', 'take A to B': 'tˈeɪk ˈeɪ tə bˈiː'})  # 2017 11월 고2(2017-11-g2), 모두 동사


def ensure_models():
    os.makedirs(MODEL_DIR, exist_ok=True)
    for f in FILES:
        p = os.path.join(MODEL_DIR, f)
        if not os.path.exists(p):
            print('다운로드:', f)
            subprocess.run(['curl', '-sSL', '-o', p, BASE + f], check=True)
    return [os.path.join(MODEL_DIR, f) for f in FILES]

def main(path):
    src = open(path, encoding='utf8').read()
    data = re.search(r'DATA:START ==== \*/([\s\S]*?)/\* ==== DATA:END', src).group(1)
    vocab = data.split('vocab:', 1)[1].split('map:', 1)[0]
    words = re.findall(r"\bw:\s*'([^']+)'", vocab)
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(*ensure_models())
    out, tmp = {}, tempfile.mkdtemp()
    for w in words:
        s, sr = k.create(WPRON.get(w, w), voice=VOICE, speed=SPEED, lang='en-us', is_phonemes=w in WPRON)
        wav, mp3 = os.path.join(tmp, 'a.wav'), os.path.join(tmp, 'a.mp3')
        sf.write(wav, s, sr)
        trim = 'silenceremove=start_periods=1:start_threshold=-45dB'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af',
                        f'{trim},areverse,{trim},areverse,apad=pad_dur=0.08',
                        '-ac', '1', '-ar', '24000', '-b:a', '48k', mp3], check=True)
        out[w] = 'data:audio/mpeg;base64,' + base64.b64encode(open(mp3, 'rb').read()).decode()
        print(f'{w:<20} {k.tokenizer.phonemize(w, "en-us")}')
    body = 'var AUDIO = {\n' + ',\n'.join(f'  {json.dumps(w)}: "{d}"' for w, d in out.items()) + '\n};'
    src = re.sub(r'(/\* ==== AUDIO:START ==== \*/\n)[\s\S]*?(\n/\* ==== AUDIO:END ==== \*/)',
                 lambda m: m.group(1) + body + m.group(2), src)
    open(path, 'w', encoding='utf8').write(src)
    print(f'발음 {len(out)}개 넣음, 페이지 {len(src.encode()) // 1024}KB')

if __name__ == '__main__':
    main(sys.argv[1])
