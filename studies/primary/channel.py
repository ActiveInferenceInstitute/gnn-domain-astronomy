"""Controlled observation channel for 06.primary."""
import itertools

def filters(study,p,phase):
    """Controlled prefixes, conditional on the availability of each named channel."""
    def packet(label,likelihood,obs,persist=1.0):
        return dict(generated_model=f"{study}/{phase}/{label}",prior=[0.5,0.5],likelihood=likelihood,
            transition=[[persist,1-persist],[1-persist,persist]],observations=obs)
    def binary(x):return [[x,1-x],[1-x,x]]
    return [packet("released-first-exposure",binary(p["accuracy"]),[1])]
