package com.exemplo.service;

import com.exemplo.model.Pagamento;
import com.exemplo.repository.PagamentoRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class PagamentoService {

    @Autowired
    private PagamentoRepository pagamentoRepository;

    /**
     * Processa um pagamento. Valida o valor antes de persistir.
     * @param pagamento objeto com dados do pagamento
     * @return true se processado com sucesso, false se inválido
     */
    public boolean processar(Pagamento pagamento) {
        if (pagamento == null) {
            throw new IllegalArgumentException("Pagamento não pode ser nulo");
        }
        if (pagamento.getValor() <= 0) {
            return false;
        }
        return pagamentoRepository.save(pagamento) != null;
    }

    /**
     * Busca pagamento por ID.
     * @throws RuntimeException se não encontrado
     */
    public Pagamento buscarPorId(Long id) {
        return pagamentoRepository.findById(id)
            .orElseThrow(() -> new RuntimeException("Pagamento não encontrado: " + id));
    }

    /**
     * Cancela um pagamento existente.
     */
    public void cancelar(Long id) {
        Pagamento pagamento = buscarPorId(id);
        pagamento.setStatus("CANCELADO");
        pagamentoRepository.save(pagamento);
    }
}
