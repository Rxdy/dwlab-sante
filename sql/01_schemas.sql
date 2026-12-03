-- Trois zones : staging (copie des sources), entrepôt (modèle en étoile), Data Mart (lu par Power BI)
CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS dwh;
CREATE SCHEMA IF NOT EXISTS dm;
COMMENT ON SCHEMA stg IS 'Staging : copie des sources, sans transformation, avec date de capture et empreintes';
COMMENT ON SCHEMA dwh IS 'Entrepôt : modèle en étoile (faits et dimensions)';
COMMENT ON SCHEMA dm  IS 'Data Mart : vues lues par Power BI';
