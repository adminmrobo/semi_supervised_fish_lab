#!/usr/bin/env python3
"""편마다 kg.json·refs.json·meta.json을 만든다 (ai-lab-retrofit 6장 형식)."""
import json, os, re
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kg')
os.makedirs(OUT, exist_ok=True)
T = lambda x: 'lab:topic/' + x

REFS = {
 'chapelle2006semi': ('book', 'Semi-Supervised Learning', [('Chapelle','Olivier'),('Schölkopf','Bernhard'),('Zien','Alexander')], 2006, 'MIT Press'),
 'zhu2009introduction': ('book', 'Introduction to Semi-Supervised Learning', [('Zhu','Xiaojin'),('Goldberg','Andrew B.')], 2009, 'Morgan & Claypool'),
 'yarowsky1995unsupervised': ('paper-conference', 'Unsupervised Word Sense Disambiguation Rivaling Supervised Methods', [('Yarowsky','David')], 1995, 'ACL'),
 'zhu2002learning': ('report', 'Learning from Labeled and Unlabeled Data with Label Propagation', [('Zhu','Xiaojin'),('Ghahramani','Zoubin')], 2002, 'CMU Technical Report CMU-CALD-02-107'),
 'zhou2004learning': ('paper-conference', 'Learning with Local and Global Consistency', [('Zhou','Dengyong'),('Bousquet','Olivier'),('Lal','Thomas Navin'),('Weston','Jason'),('Schölkopf','Bernhard')], 2004, 'NeurIPS'),
 'lee2013pseudo': ('paper-conference', 'Pseudo-Label: The Simple and Efficient Semi-Supervised Learning Method for Deep Neural Networks', [('Lee','Dong-Hyun')], 2013, 'ICML Workshop on Challenges in Representation Learning'),
 'oliver2018realistic': ('paper-conference', 'Realistic Evaluation of Deep Semi-Supervised Learning Algorithms', [('Oliver','Avital'),('Odena','Augustus'),('Raffel','Colin'),('Cubuk','Ekin D.'),('Goodfellow','Ian')], 2018, 'NeurIPS'),
 'cover1967nearest': ('article-journal', 'Nearest Neighbor Pattern Classification', [('Cover','Thomas'),('Hart','Peter')], 1967, 'IEEE Transactions on Information Theory'),
}

def page(slug, number, title, about, refs, items, edges, quizzes, sims, basis):
    nodes = []; E = []
    def N(i, t, ko, en, anc, lv=2, d=None, fam='ml-basics', cov='explained', src=None):
        n = {'id': i, 'type': t, 'label': {'ko': ko, 'en': en}, 'page': slug, 'anchor': anc, 'level': lv, 'status': 'known',
             'confidence': 'high', 'coverage': cov, 'family': fam, 'match': [], 'domain': ['ai']}
        if d: n['definition'] = {'ko': d}
        if src: n['source'] = [{'ref': r, 'loc': ''} for r in src]
        nodes.append(n)
    for it in items: N(*it)
    for (i, ko, anc, target) in sims:
        N(i, 'Simulation', ko, ko, anc, 1); E.append((target, 'demonstratedBy', i, anc))
    for (i, ko, anc, target) in quizzes:
        N(i, 'QuizItem', ko, ko, anc, 1); E.append((i, 'assesses', target, anc))
    for r in refs:
        typ, ttl, au, yr, ct = REFS[r]
        N('lab:work/' + r, 'Work', f'{au[0][0]}{" 외" if len(au) > 1 else ""} ({yr}) {ct}', ttl, '#export', 2)
    for n in nodes:
        if n['type'] == 'Claim':
            for s in n.get('source', []): E.append((n['id'], 'assertedIn', 'lab:work/' + s['ref'], n['anchor']))
    E += edges
    kg = {'version': '1.0', 'page': slug, 'nodes': nodes,
          'edges': [{'s': s, 'p': 'lab:' + p, 'o': o, 'anchor': a, 'confidence': 'high'} for (s, p, o, a) in E]}
    R = []
    for r in refs:
        typ, ttl, au, yr, ct = REFS[r]
        sup = [n['id'] for n in nodes if n['type'] == 'Claim' and any(s['ref'] == r for s in n.get('source', []))]
        R.append({'id': r, 'type': typ, 'title': ttl, 'author': [{'family': f, 'given': g} for f, g in au], 'issued': {'date-parts': [[yr]]},
                  'container-title': ct, 'lab': {'work': 'lab:work/' + r, 'role': 'primary' if r in basis else 'background', 'supports': sup, 'locs': [],
                  'verified': {'title': True, 'author': True, 'year': True, 'container': True, 'pages': False, 'doi': False},
                  'checkedBy': '저자가 알려진 서지 정보로 작성 (쪽수·DOI 대조 안 함)', 'checkedSource': 'page'}})
    meta = {'title': title, 'number': number, 'series': '반지도학습 물고기 연구실', 'about': about, 'basedOn': basis, 'educationalLevel': '입문',
            'creator': [{'name': '안상선', 'role': 'author'}], 'contributor': [{'name': 'AI 보조 제작', 'role': 'assistant'}],
            'date': '2026-12-23', 'version': '1.0', 'language': ['ko'], 'license': '', 'url': 'https://adminmrobo.github.io/semi_supervised_fish_lab/' + slug + '.html',
            'registry': 'KG_00_registry 0.2', 'learningResourceType': 'interactive explainer', 'seeAlso': '',
            'suggestedCitation': f'안상선 (2026). {title}. 반지도학습 물고기 연구실, v1.0.'}
    d = os.path.join(OUT, slug); os.makedirs(d, exist_ok=True)
    for n_, o in (('kg.json', kg), ('refs.json', R), ('meta.json', meta)):
        json.dump(o, open(os.path.join(d, n_), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(slug, len(nodes), 'nodes', len(kg['edges']), 'edges')


C = 'lab:concept/'; M = 'lab:method/'; L = 'lab:limitation/'; AN = 'lab:analogy/'; CL = 'lab:claim/'; Q = 'lab:question/'
page('index', '1편', '반지도학습 — 라벨 4마리로 물고기 91마리 가르기',
 [T('supervised-learning'), T('unsupervised-learning'), M+'self-training', M+'label-propagation'],
 ['chapelle2006semi','zhu2009introduction','yarowsky1995unsupervised','zhu2002learning','zhou2004learning','lee2013pseudo','oliver2018realistic','cover1967nearest'],
 [(C+'semi-supervised-learning','Concept','반지도학습','semi-supervised learning','#three',1,'라벨 있는 데이터 조금과 라벨 없는 데이터 많이를 함께 써서 배우는 방법.'),
  (C+'label','Term','라벨','label','#three',1,'데이터에 붙인 정답. 여기서는 물고기 종 이름.'),
  (C+'baseline','Concept','기준선','baseline','#lv1',1,'라벨 있는 데이터만으로 낸 점수. 새 방법이 나아졌는지 비교하는 출발점.'),
  (M+'one-nn','Method','가장 가까운 한 마리 따라가기(1-NN)','1-nearest neighbor','#lv1',1,'라벨 물고기 중 가장 가까운 한 마리의 종을 따른다.'),
  (C+'standardized-distance','Concept','퍼진 폭으로 나눈 거리','standardized distance','#lv1',2,'각 값을 표준편차로 나눈 뒤 피타고라스로 잰 거리.'),
  (C+'pseudo-label','Concept','가짜 라벨','pseudo-label','#lv2',1,'사람이 아니라 모델이 예측해서 붙인 임시 라벨.'),
  (C+'confidence','Concept','확신도','confidence','#lv2',2,'1 − d1 ÷ d2. 가장 가까운 라벨까지 거리와 다른 종 라벨까지 거리의 비율.'),
  (M+'self-training','Method','자기 학습','self-training','#lv3',2,'확신도가 문턱 이상인 예측만 가짜 라벨로 붙이고 다시 예측하기를 반복.'),
  (C+'confidence-threshold','Concept','확신 문턱','confidence threshold','#lv3',2,'가짜 라벨을 붙일 최소 확신도.'),
  (M+'label-propagation','Method','이웃 따라 퍼뜨리기','label propagation','#lv4',2,'라벨 있는 물고기에 가장 가까운 라벨 없는 물고기부터 한 마리씩 라벨을 넘긴다.'),
  (C+'cluster-assumption','Concept','무리 가정','cluster assumption','#lv4',2,'가까운 데이터는 같은 종(같은 무리)이라는 가정.'),
  (L+'confirmation-bias','Limitation','틀린 답을 다시 외우기','confirmation bias','#lv2',2,'예측을 전부 가짜 라벨로 붙이면 모델이 자기 답을 다시 배울 뿐이다.'),
  (L+'threshold-stall','Limitation','문턱이 높으면 멈춤','threshold stall','#lv3',2),
  (L+'overlap','Limitation','종이 겹치면 틀린 라벨이 퍼짐','class overlap','#lv5',2),
  (L+'seed-error','Limitation','처음 라벨이 틀리면 무리 전체가 틀림','seed label error','#lv5',2),
  (AN+'bird-photos','Analogy','사진 4장으로 새 구별하기 ↔ 라벨 4마리 1-NN','four bird photos','#lv1',1),
  (AN+'paint','Analogy','물감 방울 번지기 ↔ 라벨 퍼뜨리기','paint drops','#lv4',1),
  (AN+'rumor','Analogy','잘못된 소문 ↔ 틀린 처음 라벨','rumor','#lv5',1),
  (CL+'baseline-84','Claim','라벨 4마리 1-NN은 시험 31마리 중 26마리(84%)를 맞힌다(이 페이지 나눔)','4 labels give 84%','#lv1',2,None,'ml-basics','explained',['cover1967nearest']),
  (CL+'spread-97','Claim','네 종에서 라벨 퍼뜨리기는 300번 평균 85%를 97%로 올린다(이 페이지 모형)','propagation lifts 85% to 97%','#duel',2,None,'ml-basics','explained',['zhu2002learning','zhou2004learning']),
  (CL+'overlap-small-gain','Claim','종이 겹치는 다섯 종에서는 70%에서 72%로 조금만 오른다(이 페이지 모형)','small gain under overlap','#duel',2,None,'ml-basics','explained',['oliver2018realistic','chapelle2006semi','zhu2009introduction']),
  (CL+'pseudo-label-method','Claim','가짜 라벨로 다시 학습하는 방법은 단어 뜻 구분과 신경망 분류에서 쓰였다','pseudo-labeling history','#lv3',3,None,'ml-basics','mentioned',['yarowsky1995unsupervised','lee2013pseudo']),
  ('lab:metric/test-accuracy','Metric','시험 정확도(사람이 확인한 시험 자료)','test accuracy','#lv1',1),
  ('lab:dataset/fish-market-4','Dataset','Fish Market 네 종 122마리(도미·농어·강꼬치고기·빙어)','Fish Market four species','#big',1),
  (Q+'active-learning','Question','라벨을 몇 개 더 달 수 있다면 어느 물고기에 다는 게 가장 이득일까?','Which fish to label next?','#outro',3)],
 [(C+'semi-supervised-learning','broader',T('supervised-learning'),'#three'),(C+'semi-supervised-learning','broader',T('unsupervised-learning'),'#three'),
  (M+'one-nn','broader',T('knn'),'#lv1'),(C+'cluster-assumption','broader',T('clustering'),'#lv4'),(C+'baseline','broader',T('data-splitting'),'#lv1'),
  (M+'self-training','broader',C+'semi-supervised-learning','#lv3'),(M+'label-propagation','broader',C+'semi-supervised-learning','#lv4'),
  (C+'baseline','prerequisiteOf',C+'confidence','#lv2'),(C+'confidence','prerequisiteOf',M+'self-training','#lv3'),(M+'self-training','prerequisiteOf',M+'label-propagation','#lv4'),
  (C+'pseudo-label','hasLimitation',L+'confirmation-bias','#lv2'),(L+'confirmation-bias','addressedBy',C+'confidence-threshold','#lv3'),
  (C+'confidence-threshold','hasLimitation',L+'threshold-stall','#lv3'),(L+'threshold-stall','addressedBy',M+'label-propagation','#lv4'),
  (M+'label-propagation','hasLimitation',L+'overlap','#lv5'),(M+'label-propagation','hasLimitation',L+'seed-error','#lv5'),
  (M+'self-training','contrastsWith',M+'label-propagation','#duel'),
  (C+'confidence-threshold','partOf',M+'self-training','#lv3'),(C+'standardized-distance','partOf',M+'one-nn','#lv1'),
  (AN+'bird-photos','analogyOf',M+'one-nn','#lv1'),(AN+'paint','analogyOf',M+'label-propagation','#lv4'),(AN+'rumor','analogyOf',L+'seed-error','#lv5'),
  (CL+'baseline-84','measuredBy','lab:metric/test-accuracy','#lv1'),(CL+'spread-97','measuredBy','lab:metric/test-accuracy','#duel'),
  (M+'one-nn','evaluatedOn','lab:dataset/fish-market-4','#lv1'),(C+'label','partOf',C+'semi-supervised-learning','#three'),(L+'seed-error','raises',Q+'active-learning','#outro'),
  (C+'pseudo-label','broader',T('supervised-learning'),'#lv2'),(C+'confidence','broader',T('supervised-learning'),'#lv2'),(C+'confidence-threshold','broader',T('supervised-learning'),'#lv3'),
  (M+'self-training','broader',T('supervised-learning'),'#lv3'),(M+'label-propagation','broader',T('clustering'),'#lv4'),(L+'confirmation-bias','broader',T('supervised-learning'),'#lv2'),
  (C+'standardized-distance','broader',T('knn'),'#lv1'),(C+'label','broader',T('supervised-learning'),'#three')],
 [('lab:quiz/q1','퀴즈: 기준선을 먼저 재는 이유','#lv1',C+'baseline'),('lab:quiz/q2','퀴즈: 확신도 계산','#lv2',C+'confidence'),('lab:quiz/q3','퀴즈: 문턱이 아주 높을 때','#lv3',C+'confidence-threshold'),
  ('lab:quiz/q4','퀴즈: 퍼뜨리기의 가정','#lv4',C+'cluster-assumption'),('lab:quiz/q5','퀴즈: 틀린 처음 라벨','#lv5',L+'seed-error')],
 [('lab:sim/fish-map','도구 1 어시장 물고기 지도','#lv1',C+'baseline'),('lab:sim/confidence','도구 2 확신도 계산기','#lv2',C+'confidence'),('lab:sim/self-training','도구 3 자기 학습 실험대','#lv3',M+'self-training'),
  ('lab:sim/propagation','도구 4 라벨 퍼뜨리기 재생기','#lv4',M+'label-propagation'),('lab:sim/break','도구 5 가정 깨뜨리기 실험대','#lv5',L+'overlap'),('lab:sim/duel','300번 다시 뽑기 측정기','#duel',C+'semi-supervised-learning')],
 ['chapelle2006semi','zhu2002learning','lee2013pseudo'])
