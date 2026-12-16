"""Conseils pour installer l'application web sur un téléphone."""
import streamlit as st


def page() -> None:
    st.title("📱 Installer sur mon téléphone")
    st.markdown(
        "Cette application fonctionne dans le navigateur du téléphone. Vous pouvez ajouter un raccourci "
        "à l’écran d’accueil pour l’ouvrir comme une application et retrouver son icône. "
        "Aucun téléchargement depuis une boutique ni compte supplémentaire n’est nécessaire."
    )
    st.info("Ouvrez d’abord le lien public de l’application sur votre téléphone. L’installation nécessite "
            "une connexion Internet et une adresse sécurisée en HTTPS (c’est le cas du lien Streamlit Cloud).")
    android, ios = st.tabs(["🤖 Android", "🍎 iPhone / iPad"])
    with android:
        st.subheader("Android — Chrome")
        st.markdown(
            "1. Ouvrez le lien de l’application dans **Chrome**.\n"
            "2. Touchez le menu **⋮** en haut à droite.\n"
            "3. Touchez **Installer l’application** ou **Ajouter à l’écran d’accueil**. Le libellé dépend "
            "de la version de Chrome.\n"
            "4. Confirmez, puis ouvrez l’icône BRVM depuis l’écran d’accueil."
        )
        st.caption("Si l’option d’installation n’apparaît pas, choisissez « Ajouter à l’écran d’accueil » "
                   "ou ouvrez le lien dans Chrome plutôt que dans un navigateur intégré à une autre application.")
    with ios:
        st.subheader("iPhone / iPad — Safari")
        st.markdown(
            "1. Ouvrez le lien dans **Safari**.\n"
            "2. Touchez le bouton **Partager** (le carré avec la flèche vers le haut).\n"
            "3. Faites défiler les options et touchez **Sur l’écran d’accueil**.\n"
            "4. Vérifiez le nom, puis touchez **Ajouter**."
        )
        st.caption("Sur iPhone et iPad, utilisez Safari pour cette opération ; le menu de partage des autres "
                   "navigateurs peut proposer une procédure différente.")
    with st.expander("Que fait l’icône installée ?"):
        st.markdown(
            "Elle ouvre cette application web hébergée sur Internet dans une fenêtre dédiée. "
            "La progression dépend du profil et du serveur : l’icône ne crée pas de sauvegarde locale. "
            "Une connexion reste nécessaire pour les cours, les calculs et l’enregistrement. "
            "Cette version n’est pas une application native publiée sur Google Play ou l’App Store."
        )
    st.subheader("Conseils d’utilisation sur petit écran")
    st.markdown(
        "- Repliez le menu latéral avec **☰** pour agrandir la zone de lecture.\n"
        "- Faites défiler les onglets horizontalement si tous ne sont pas visibles.\n"
        "- Pour conserver votre progression, créez un profil et exportez régulièrement votre sauvegarde "
        "depuis la page « Ma progression » si l’instance est hébergée sur Streamlit Cloud."
    )
