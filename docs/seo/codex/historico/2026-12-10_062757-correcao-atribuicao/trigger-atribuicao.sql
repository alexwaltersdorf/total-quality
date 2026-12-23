-- Corpo da funcao consultado em 10/12/2026; evidencia estatica, nao executar.
declare v_cod text;
begin
  if new.role = 'user' and new.conteudo is not null then
    v_cod := substring(upper(new.conteudo) from 'TQ-([A-HJ-NP-Z2-9]{5})');
    if v_cod is not null then
      update public.ana_ads_clicks
         set phone = new.phone, linked_at = now(), linked_message_id = new.id
       where codigo = 'TQ-' || v_cod and phone is null;
    end if;
  end if;
  return new;
end
