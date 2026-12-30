/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   heap.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:29:02 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:29:05 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

int	heap_init(t_heap *h, int capacity)
{
	h->size = 0;
	h->capacity = 0;
	h->data = NULL;
	if (capacity <= 0)
		return (0);
	h->data = malloc(sizeof(t_request) * capacity);
	if (h->data == NULL)
		return (0);
	h->capacity = capacity;
	return (1);
}

void	heap_free(t_heap *h)
{
	free(h->data);
	h->data = NULL;
	h->size = 0;
	h->capacity = 0;
}

t_request	*heap_top(t_heap *h)
{
	if (h->size == 0)
		return (NULL);
	return (&h->data[0]);
}

int	heap_push(t_heap *h, t_request req)
{
	if (h->size >= h->capacity)
		return (0);
	h->data[h->size] = req;
	h->size++;
	heap_sift_up(h, h->size - 1);
	return (1);
}

t_request	heap_pop(t_heap *h)
{
	t_request	top;

	top.key = 0;
	top.coder_id = -1;
	if (h->size == 0)
		return (top);
	top = h->data[0];
	h->size--;
	h->data[0] = h->data[h->size];
	heap_sift_down(h, 0);
	return (top);
}
