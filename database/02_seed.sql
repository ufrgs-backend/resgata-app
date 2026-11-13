-- =====================================================================
-- RESGATA APP - Dados de teste (rodar DEPOIS do 01_schema.sql)
-- Dados fictícios. As senhas são hashes de exemplo, não use em produção.
-- =====================================================================

INSERT INTO usuarios (nome, email, senha_hash, tipo_perfil, telefone) VALUES
  ('Ana Souza',            'ana@teste.com',      '$2b$12$exemploHashAnaxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'comum',      '51999990001'),
  ('Bruno Lima',           'bruno@teste.com',    '$2b$12$exemploHashBrunoxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'voluntario', '51999990002'),
  ('ONG Patas do Sul',     'contato@patas.org',  '$2b$12$exemploHashOngxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'ong',        '5133330003'),
  ('Carla Mendes',         'carla@teste.com',    '$2b$12$exemploHashCarlaxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'voluntario', '51999990004');

INSERT INTO animais (nome, especie, raca, genero, porte, idade_aprox, vacinado, castrado, descricao, usuario_id) VALUES
  ('Thor',  'Cachorro', 'Vira-lata', 'Macho', 'medio',   '3 anos',  true,  true,  'Caramelo, coleira azul, muito dócil.',            1),
  (NULL,    'Gato',     NULL,        'Femea', 'pequeno', '1 ano',   false, false, 'Gata tigrada encontrada na praça, assustada.',    2),
  ('Luna',  'Cachorro', 'SRD',       'Femea', 'pequeno', '2 anos',  true,  true,  'Resgatada, castrada, ótima com crianças.',        3),
  ('Mingau','Gato',     'Siamês',    'Macho', 'pequeno', '4 meses', true,  false, 'Filhote brincalhão, pronto para adoção.',         3),
  (NULL,    'Cachorro', NULL,        'Macho', 'grande',  'adulto',  false, false, 'Atropelado, mancando da pata traseira.',          4);

INSERT INTO fotos_animais (animal_id, foto_url) VALUES
  (1, 'https://exemplo.com/fotos/thor-1.jpg'),
  (1, 'https://exemplo.com/fotos/thor-2.jpg'),
  (3, 'https://exemplo.com/fotos/luna-1.jpg'),
  (4, 'https://exemplo.com/fotos/mingau-1.jpg');

INSERT INTO ocorrencias (usuario_id, animal_id, tipo, status, localizacao_texto, latitude, longitude) VALUES
  (1, 1, 'perdido',    'pendente',       'Cidade Baixa, Porto Alegre - RS', -30.0390, -51.2210),
  (2, 2, 'encontrado', 'pendente',       'Praça da Encol, Porto Alegre - RS', -30.0270, -51.1880),
  (4, 5, 'resgate',    'em_atendimento', 'Av. Ipiranga, Porto Alegre - RS', -30.0560, -51.2080);

INSERT INTO anuncios_adocao (animal_id, responsavel_id, status, criterios_adocao) VALUES
  (3, 3, 'disponivel', 'Entrevista + termo de responsabilidade. Casa com pátio fechado.'),
  (4, 3, 'disponivel', 'Telas nas janelas obrigatórias. Visita pós-adoção.');

INSERT INTO campanhas_doacao (usuario_id, titulo, descricao, meta_arrecadacao, valor_arrecadado, status, prazo) VALUES
  (3, 'Ração para o abrigo', 'Precisamos de ração para 40 cães durante o inverno.', 1500.00, 320.00, 'aberta', CURRENT_DATE + 30),
  (3, 'Cirurgia do Thor',    'Ajuda com custos veterinários de cirurgia ortopédica.', 2500.00, 2500.00, 'concluida', CURRENT_DATE - 5);

INSERT INTO itens_campanha (campanha_id, nome_item, status_item) VALUES
  (1, 'Ração adulto 15kg', 'em_falta'),
  (1, 'Areia sanitária',   'em_falta'),
  (1, 'Vermífugo',         'atendido');

INSERT INTO disponibilidade_voluntarios (usuario_id, tipo_ajuda, regiao_atuacao, status_disponibilidade) VALUES
  (2, 'Transporte',      'Zona Norte - Porto Alegre', 'disponivel_hoje'),
  (4, 'Lar temporário',  'Centro - Porto Alegre',     'disponivel_hoje'),
  (4, 'Transporte',      'Centro - Porto Alegre',     'indisponivel');

INSERT INTO tarefas (ocorrencia_id, animal_id, responsavel_id, titulo, descricao, prioridade, status, prazo) VALUES
  (3,    5, 4, 'Levar ao veterinário', 'Avaliar a pata traseira do cão resgatado.', 'alta',  'pendente',  now() + interval '1 day'),
  (NULL, 3, 3, 'Vacina V10 reforço',   'Reforço anual da Luna.',                    'media', 'pendente',  now() + interval '15 days'),
  (NULL, 4, 3, 'Castração do Mingau',  'Agendar quando completar 6 meses.',         'baixa', 'pendente',  now() + interval '60 days'),
  (2,    2, 2, 'Procurar tutor',       'Divulgar fotos nos grupos do bairro.',      'media', 'concluida', NULL);
