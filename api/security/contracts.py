from account.models import CustomUser
from api.models.project import Project
from api.models.contract import Contract
from api.models.proposals import Proposals
from api.models.proposals_negociation import ProposalsNegotiation
from django.shortcuts import get_object_or_404




class VerifingContractStepCreation:
    
    CLASS_MAP = {
        "proposals": Proposals,
        "proposals_negotiation": ProposalsNegotiation,
    }

    KEYS_DICTS =  ["proposals", "proposals_negotiation"]

    def __init__(self, 
                 user,
                 role,
                 proposal,
                 key_proposal,
                 project,
                ):
        pass
    