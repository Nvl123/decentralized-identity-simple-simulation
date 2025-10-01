import streamlit as st
import hashlib
import json
from datetime import datetime
import secrets

# Inisialisasi session state
if 'identities' not in st.session_state:
    st.session_state.identities = {}
if 'documents' not in st.session_state:
    st.session_state.documents = {}
if 'issued_docs' not in st.session_state:
    st.session_state.issued_docs = {}

# Fungsi helper
def generate_did():
    """Generate Decentralized Identifier (DID)"""
    random_bytes = secrets.token_hex(16)
    return f"did:example:{random_bytes}"

def generate_keypair():
    """Simulasi generate keypair (simplified)"""
    private_key = secrets.token_hex(32)
    public_key = hashlib.sha256(private_key.encode()).hexdigest()
    return private_key, public_key

def create_signature(data, private_key):
    """Simulasi digital signature"""
    data_str = json.dumps(data, sort_keys=True)
    combined = data_str + private_key
    return hashlib.sha256(combined.encode()).hexdigest()

def verify_signature(data, signature, public_key):
    """Verifikasi digital signature"""
    # Cari private key dari public key (hanya untuk simulasi)
    for identity in st.session_state.identities.values():
        if identity['public_key'] == public_key:
            expected_sig = create_signature(data, identity['private_key'])
            return expected_sig == signature
    return False

# UI Header
st.title("🔐 Simulasi Decentralized Identity (DID)")
st.markdown("**Platform Edukasi untuk Memahami DID dan Verifiable Credentials**")
st.divider()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "👤 Buat Identitas", 
    "📄 Terbitkan Dokumen", 
    "📥 Terima Dokumen",
    "✅ Verifikasi Dokumen"
])

# Tab 1: Buat Identitas
with tab1:
    st.header("Buat Identitas Desentralisasi")
    st.markdown("Identitas ini akan memiliki DID unik dan pasangan kunci kriptografi")
    
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("Nama Lengkap", key="identity_name")
        role = st.selectbox("Peran", ["Individu", "Penerbit Dokumen", "Organisasi"])
    
    with col2:
        email = st.text_input("Email", key="identity_email")
        organization = st.text_input("Organisasi (opsional)")
    
    if st.button("🔑 Generate Identitas DID", type="primary"):
        if name and email:
            did = generate_did()
            private_key, public_key = generate_keypair()
            
            identity = {
                'did': did,
                'name': name,
                'email': email,
                'role': role,
                'organization': organization,
                'private_key': private_key,
                'public_key': public_key,
                'created_at': datetime.now().isoformat()
            }
            
            st.session_state.identities[did] = identity
            
            st.success(f"✅ Identitas berhasil dibuat untuk {name}!")
            st.info(f"**DID:** `{did}`")
            
            with st.expander("🔍 Lihat Detail Identitas"):
                st.json({
                    'DID': did,
                    'Nama': name,
                    'Email': email,
                    'Peran': role,
                    'Public Key': public_key[:32] + "...",
                    'Private Key': "***RAHASIA***"
                })
        else:
            st.error("Nama dan email harus diisi!")
    
    # Tampilkan identitas yang sudah ada
    if st.session_state.identities:
        st.divider()
        st.subheader("📋 Identitas yang Terdaftar")
        for did, identity in st.session_state.identities.items():
            with st.expander(f"{identity['name']} - {identity['role']}"):
                st.write(f"**DID:** `{did}`")
                st.write(f"**Email:** {identity['email']}")
                st.write(f"**Public Key:** `{identity['public_key'][:32]}...`")
                st.write(f"**Dibuat:** {identity['created_at']}")

# Tab 2: Terbitkan Dokumen
with tab2:
    st.header("Terbitkan Verifiable Credential")
    st.markdown("Terbitkan dokumen digital yang dapat diverifikasi")
    
    if not st.session_state.identities:
        st.warning("⚠️ Buat identitas terlebih dahulu di tab 'Buat Identitas'")
    else:
        col1, col2 = st.columns(2)
        
        with col1:
            issuer_options = {
                f"{id['name']} ({id['role']})": did 
                for did, id in st.session_state.identities.items()
            }
            selected_issuer = st.selectbox(
                "Pilih Penerbit (Issuer)",
                options=list(issuer_options.keys())
            )
            issuer_did = issuer_options[selected_issuer]
            
            doc_type = st.selectbox(
                "Jenis Dokumen",
                ["Ijazah", "Sertifikat", "Lisensi", "ID Card", "Lainnya"]
            )
        
        with col2:
            subject_options = {
                f"{id['name']}": did 
                for did, id in st.session_state.identities.items()
            }
            selected_subject = st.selectbox(
                "Pilih Penerima (Subject)",
                options=list(subject_options.keys())
            )
            subject_did = subject_options[selected_subject]
            
            credential_title = st.text_input("Judul Dokumen")
        
        credential_data = st.text_area(
            "Data Dokumen (JSON atau teks bebas)",
            height=150,
            placeholder='{"degree": "Sarjana Komputer", "gpa": "3.8", "year": "2024"}'
        )
        
        valid_until = st.date_input("Berlaku Hingga")
        
        if st.button("📝 Terbitkan Dokumen", type="primary"):
            if credential_title and credential_data:
                doc_id = f"vc:{secrets.token_hex(8)}"
                
                # Parse credential data
                try:
                    parsed_data = json.loads(credential_data)
                except:
                    parsed_data = {"content": credential_data}
                
                credential = {
                    '@context': ['https://www.w3.org/2018/credentials/v1'],
                    'id': doc_id,
                    'type': ['VerifiableCredential', doc_type],
                    'issuer': issuer_did,
                    'issuanceDate': datetime.now().isoformat(),
                    'expirationDate': valid_until.isoformat(),
                    'credentialSubject': {
                        'id': subject_did,
                        'title': credential_title,
                        'data': parsed_data
                    }
                }
                
                # Buat signature
                issuer_identity = st.session_state.identities[issuer_did]
                signature = create_signature(credential, issuer_identity['private_key'])
                
                credential['proof'] = {
                    'type': 'Ed25519Signature2020',
                    'created': datetime.now().isoformat(),
                    'proofPurpose': 'assertionMethod',
                    'verificationMethod': issuer_identity['public_key'],
                    'signature': signature
                }
                
                st.session_state.documents[doc_id] = credential
                
                # Tambahkan ke issued docs
                if subject_did not in st.session_state.issued_docs:
                    st.session_state.issued_docs[subject_did] = []
                st.session_state.issued_docs[subject_did].append(doc_id)
                
                st.success(f"✅ Dokumen berhasil diterbitkan!")
                st.info(f"**Document ID:** `{doc_id}`")
                
                with st.expander("🔍 Lihat Verifiable Credential"):
                    st.json(credential)
            else:
                st.error("Judul dan data dokumen harus diisi!")

# Tab 3: Terima Dokumen
with tab3:
    st.header("Dokumen yang Diterima")
    st.markdown("Lihat dokumen yang telah diterbitkan untuk identitas Anda")
    
    if not st.session_state.identities:
        st.warning("⚠️ Buat identitas terlebih dahulu")
    else:
        viewer_options = {
            f"{id['name']}": did 
            for did, id in st.session_state.identities.items()
        }
        selected_viewer = st.selectbox(
            "Pilih Identitas",
            options=list(viewer_options.keys()),
            key="doc_viewer"
        )
        viewer_did = viewer_options[selected_viewer]
        
        if viewer_did in st.session_state.issued_docs:
            docs = st.session_state.issued_docs[viewer_did]
            st.success(f"📚 Ditemukan {len(docs)} dokumen")
            
            for doc_id in docs:
                if doc_id in st.session_state.documents:
                    doc = st.session_state.documents[doc_id]
                    issuer_name = st.session_state.identities[doc['issuer']]['name']
                    
                    with st.expander(f"📄 {doc['credentialSubject']['title']} (dari {issuer_name})"):
                        st.write(f"**Document ID:** `{doc_id}`")
                        st.write(f"**Jenis:** {doc['type'][1]}")
                        st.write(f"**Penerbit:** {issuer_name}")
                        st.write(f"**Tanggal Terbit:** {doc['issuanceDate']}")
                        st.write(f"**Berlaku Hingga:** {doc['expirationDate']}")
                        st.write("**Data:**")
                        st.json(doc['credentialSubject']['data'])
                        
                        if st.button(f"Verifikasi Dokumen Ini", key=f"verify_{doc_id}"):
                            st.session_state.verify_doc_id = doc_id
                            st.rerun()
        else:
            st.info("📭 Belum ada dokumen yang diterima")

# Tab 4: Verifikasi Dokumen
with tab4:
    st.header("Verifikasi Verifiable Credential")
    st.markdown("Periksa keaslian dan validitas dokumen")
    
    if st.session_state.documents:
        doc_options = {
            f"{doc['credentialSubject']['title']} - {doc['id']}": doc_id
            for doc_id, doc in st.session_state.documents.items()
        }
        
        selected_doc = st.selectbox(
            "Pilih Dokumen untuk Diverifikasi",
            options=list(doc_options.keys())
        )
        verify_doc_id = doc_options[selected_doc]
        
        if st.button("🔍 Verifikasi Sekarang", type="primary"):
            doc = st.session_state.documents[verify_doc_id]
            
            st.subheader("Hasil Verifikasi")
            
            # Verifikasi 1: Signature
            proof = doc['proof']
            public_key = proof['verificationMethod']
            signature = proof['signature']
            
            doc_without_proof = {k: v for k, v in doc.items() if k != 'proof'}
            is_valid_signature = verify_signature(doc_without_proof, signature, public_key)
            
            if is_valid_signature:
                st.success("✅ Signature Valid - Dokumen asli dari penerbit")
            else:
                st.error("❌ Signature Tidak Valid - Dokumen mungkin telah dimodifikasi")
            
            # Verifikasi 2: Expiration
            exp_date = datetime.fromisoformat(doc['expirationDate'])
            is_not_expired = exp_date > datetime.now()
            
            if is_not_expired:
                st.success(f"✅ Dokumen Masih Berlaku (hingga {exp_date.strftime('%d/%m/%Y')})")
            else:
                st.error(f"❌ Dokumen Sudah Kedaluwarsa (sejak {exp_date.strftime('%d/%m/%Y')})")
            
            # Verifikasi 3: Issuer exists
            issuer_exists = doc['issuer'] in st.session_state.identities
            if issuer_exists:
                issuer_name = st.session_state.identities[doc['issuer']]['name']
                st.success(f"✅ Penerbit Terverifikasi: {issuer_name}")
            else:
                st.error("❌ Penerbit Tidak Ditemukan")
            
            # Verifikasi 4: Subject exists
            subject_exists = doc['credentialSubject']['id'] in st.session_state.identities
            if subject_exists:
                subject_name = st.session_state.identities[doc['credentialSubject']['id']]['name']
                st.success(f"✅ Penerima Terverifikasi: {subject_name}")
            else:
                st.warning("⚠️ Penerima Tidak Ditemukan di Sistem")
            
            st.divider()
            
            # Status Akhir
            all_valid = is_valid_signature and is_not_expired and issuer_exists
            if all_valid:
                st.success("### ✅ DOKUMEN VALID DAN TERVERIFIKASI")
            else:
                st.error("### ❌ DOKUMEN TIDAK VALID")
            
            # Detail Dokumen
            with st.expander("📋 Detail Lengkap Dokumen"):
                st.json(doc)
    else:
        st.info("📭 Belum ada dokumen yang diterbitkan")

# Sidebar Info
with st.sidebar:
    st.header("ℹ️ Tentang DID")
    st.markdown("""
    **Decentralized Identity (DID)** adalah sistem identitas digital yang memberikan kontrol penuh kepada individu atas data mereka.
    
    **Komponen Utama:**
    - **DID**: Identifier unik yang terdesentralisasi
    - **Verifiable Credentials**: Dokumen digital yang dapat diverifikasi
    - **Digital Signature**: Pembuktian keaslian dokumen
    - **Public/Private Key**: Kriptografi untuk keamanan
    
    **Keuntungan:**
    - ✅ Kontrol data pribadi
    - ✅ Privacy terjaga
    - ✅ Portabilitas
    - ✅ Keamanan tinggi
    """)
    
    st.divider()
    
    st.metric("Total Identitas", len(st.session_state.identities))
    st.metric("Total Dokumen", len(st.session_state.documents))
    
    if st.button("🗑️ Reset Semua Data"):
        st.session_state.identities = {}
        st.session_state.documents = {}
        st.session_state.issued_docs = {}
        st.rerun()
        