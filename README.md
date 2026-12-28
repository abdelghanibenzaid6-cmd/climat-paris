# Le climat se réchauffe-t-il à Paris ?

Analyse de la météo quotidienne à Paris de 1950 à 2025.

**Dashboard en ligne :** https://climat-paris-yz7op85mrxreurvdst8enz.streamlit.app/

## Résultats (1950-1979 comparé à 1996-2025)
- Température moyenne : +1,34 °C
- Jours à 30 °C ou plus : de 2 à 8 par an
- Pluie en été : à peu près stable (175 mm puis 184 mm)

## Démarche
1. Récupération des données avec une API
2. Vérification de la qualité (aucune valeur manquante)
3. Analyse avec pandas
4. Dashboard avec Streamlit et Plotly

## Limites
Données estimées par un modèle météo, pour un seul point à Paris.

Source : Open-Meteo (CC BY 4.0)
